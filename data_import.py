"""Strict, local-only pre-launch import for compatible BloodHound JSON and a documented generic schema.
No network calls, no Python evaluation of user data, no conversion to actual AD actions.
"""
from __future__ import annotations
import io
import json
import re
import zipfile
from pathlib import Path
from collections import defaultdict

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
MAX_EXPANDED_BYTES = 160 * 1024 * 1024
MAX_JSON_BYTES = 64 * 1024 * 1024
MAX_OBJECTS = 50000
MAX_RELATIONSHIPS = 750000
MAX_FILES = 100
ALLOWED_KINDS = {'User':'users','Group':'groups','Computer':'computers','Domain':'domains',
                 'Ou':'ous','Container':'containers','Gpo':'gpos'}
KINDS_BY_SECTION = {v:k for k,v in ALLOWED_KINDS.items()}
SUPPORTED_RELATIONS = {'MemberOf','ContainedBy','GenericAll','GenericWrite','WriteDacl','WriteOwner',
  'Owns','AddMember','ForceChangePassword','AllExtendedRights','AddSelf','GetChanges','GetChangesAll',
  'DCSync','AllowedToAct','AllowedToDelegate','AdminTo','CanRDP','ExecuteDCOM','HasSession',
  'ReadLAPSPassword','ReadGMSAPassword','WriteSPN','AddKeyCredentialLink'}

class ImportValidationError(ValueError):
    pass

def _read_json(buf, name):
    if len(buf)>MAX_JSON_BYTES:
        raise ImportValidationError(f'{name}: JSON exceeds the per-file limit of 64 MB.')
    try:
        return json.loads(buf.decode('utf-8-sig'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ImportValidationError(f'{name}: invalid UTF-8 JSON: {exc}') from exc

def _clean_string(value, field):
    if not isinstance(value,str) or not value.strip() or len(value)>512:
        raise ImportValidationError(f'{field} must be a nonempty string of at most 512 characters.')
    return value.strip()

def _check_zip(path):
    with zipfile.ZipFile(path) as z:
        names=z.infolist()
        if len(names)>MAX_FILES: raise ImportValidationError('ZIP contains too many entries.')
        total=0
        for member in names:
            p=Path(member.filename.replace('\\','/'))
            if member.is_dir() or member.filename.startswith('/') or '..' in p.parts or len(p.parts)>2:
                raise ImportValidationError('ZIP must contain JSON entries without unsafe file paths.')
            if not member.filename.lower().endswith('.json'):
                raise ImportValidationError('ZIP may contain JSON files only.')
            if member.flag_bits & 1: raise ImportValidationError('Encrypted ZIP entries are not supported.')
            if member.file_size>MAX_JSON_BYTES: raise ImportValidationError('A JSON entry exceeds 64 MB.')
            total+=member.file_size
            if total>MAX_EXPANDED_BYTES: raise ImportValidationError('ZIP expands beyond the 160 MB limit.')
        if not names:raise ImportValidationError('ZIP has no JSON files.')
        result=[]
        for member in names:
            raw=z.read(member, pwd=None)
            result.append((member.filename,_read_json(raw,member.filename)))
        return result

def inspect_bloodhound(path):
    """Validate source archive; return an intelligible preview before accepting it."""
    if path.stat().st_size>MAX_UPLOAD_BYTES:
        raise ImportValidationError('Input exceeds the 25 MB archive upload limit.')
    try:
        docs=_check_zip(path)
    except (zipfile.BadZipFile, RuntimeError, EOFError, OSError) as exc:
        raise ImportValidationError(f'Invalid or damaged ZIP archive: {exc}') from exc
    section_counts=defaultdict(int);ids=set();rel_count=0; all_docs=[]
    for filename,doc in docs:
        if not isinstance(doc,dict) or not isinstance(doc.get('data'),list):
            raise ImportValidationError(f'{filename}: BloodHound export requires a data array.')
        meta=doc.get('meta') or {}
        if not isinstance(meta,dict): raise ImportValidationError(f'{filename}: meta must be an object.')
        kind=meta.get('type')
        if not isinstance(kind,str) or kind not in set(ALLOWED_KINDS.values()) | {'aiacas','certtemplates','enterprisecas','ntauthstores','rootcas'}:
            raise ImportValidationError(f'{filename}: unrecognized or missing BloodHound meta.type.')
        section_counts[kind]+=len(doc['data'])
        for record in doc['data']:
            if not isinstance(record,dict):raise ImportValidationError(f'{filename}: object must be a JSON object.')
            sid=record.get('ObjectIdentifier')
            if not isinstance(sid,str) or not sid:raise ImportValidationError(f'{filename}: missing ObjectIdentifier.')
            ids.add(sid)
            for fld in ['Aces','Members','AllowedToAct','AllowedToDelegate','Sessions']:
                val=record.get(fld,[]) or []
                if fld=='Sessions' and isinstance(val,dict):
                    val=val.get('Results',[]) or []
                if not isinstance(val,list):raise ImportValidationError(f'{filename}: {fld} must be an array.')
                rel_count+=len(val)
        all_docs.append(doc)
    if sum(section_counts.values())>MAX_OBJECTS:raise ImportValidationError('Input exceeds the 50,000-object cap.')
    if rel_count>MAX_RELATIONSHIPS:raise ImportValidationError('Input exceeds the relationship cap.')
    if not any(k in section_counts for k in ('users','groups','computers')):
        raise ImportValidationError('BloodHound export needs at least users, groups or computers.')
    if rel_count==0:raise ImportValidationError('No supported relationship-bearing fields found.')
    return {'format':'BloodHound JSON ZIP','objects':sum(section_counts.values()),'unique_ids':len(ids),
            'relationship_entries':rel_count,'sections':dict(section_counts),'warnings':[]}

def _normalize_generic(doc):
    if not isinstance(doc,dict): raise ImportValidationError('Generic JSON must be one JSON object.')
    raw_objects=doc.get('objects',doc.get('nodes'))
    if raw_objects is None:
        raw_objects=[]
        for kind,section in ALLOWED_KINDS.items():
            records=doc.get(section,[])
            if not isinstance(records,list):raise ImportValidationError(f'{section} must be an array.')
            for ob in records:
                if not isinstance(ob,dict): raise ImportValidationError(f'{section} entries must be JSON objects.')
                raw_objects.append({**ob,'type':kind})
    edges=doc.get('relationships',doc.get('edges'))
    if not isinstance(raw_objects,list) or not isinstance(edges,list):
        raise ImportValidationError('Generic JSON requires objects/nodes and relationships/edges arrays.')
    if not raw_objects or not edges:raise ImportValidationError('Objects and relationships must both be nonempty.')
    if len(raw_objects)>MAX_OBJECTS or len(edges)>MAX_RELATIONSHIPS:
        raise ImportValidationError('Dataset exceeds object or relationship limits.')
    objects={}
    for idx,o in enumerate(raw_objects):
        if not isinstance(o,dict):raise ImportValidationError(f'Object #{idx+1} must be a JSON object.')
        sid=_clean_string(o.get('id'),f'objects[{idx}].id')
        if sid in objects:raise ImportValidationError(f'Duplicate object id: {sid}')
        kind=_clean_string(o.get('type'),f'objects[{idx}].type')
        if kind not in ALLOWED_KINDS:raise ImportValidationError(f'Unsupported object type {kind}. Supported: {sorted(ALLOWED_KINDS)}')
        name=_clean_string(o.get('name'),f'objects[{idx}].name')
        domain=o.get('domain','') or ''
        if not isinstance(domain,str) or len(domain)>512:raise ImportValidationError('domain must be a short string.')
        description=o.get('description','') or ''
        if not isinstance(description,str) or len(description)>2000:raise ImportValidationError('description must be a short string.')
        objects[sid]={'id':sid,'name':name,'type':kind,'domain':domain,'description':description}
    normalized=[]
    for idx,r in enumerate(edges):
        if not isinstance(r,dict):raise ImportValidationError(f'Edge #{idx+1} must be a JSON object.')
        source=_clean_string(r.get('source'),f'relationships[{idx}].source')
        target=_clean_string(r.get('target'),f'relationships[{idx}].target')
        relation=_clean_string(r.get('type',r.get('relation')),f'relationships[{idx}].type')
        if source not in objects or target not in objects:raise ImportValidationError(f'Edge #{idx+1} refers to a missing object.')
        # Unknown names are retained as evidence and glossary labels, not traversed.
        # A simple safe label avoids treating arbitrary input as trusted instructions.
        if relation not in SUPPORTED_RELATIONS:
            if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.:/ -]{0,79}',relation):
                raise ImportValidationError('Unsupported relation name: use a short plain-text label.')

        if relation=='MemberOf' and objects[target]['type']!='Group':
            raise ImportValidationError('MemberOf target must be a Group.')
        normalized.append({'source':source,'target':target,'type':relation})
    return objects,normalized

def generic_to_zip(doc,output_path):
    """Convert vetted generic objects and explicit directed links to parser-compatible JSON ZIP."""
    objects,edges=_normalize_generic(doc)
    records={sid:{'ObjectIdentifier':sid,'Properties':{'name':o['name'],'domain':o['domain'],
             'description':o['description']},'Aces':[],'Members':[]} for sid,o in objects.items()}
    for r in edges:
        source,target,kind=r['source'],r['target'],r['type']
        if kind=='MemberOf':records[target]['Members'].append({'ObjectIdentifier':source})
        elif kind=='ContainedBy':records[source]['ContainedBy']={'ObjectIdentifier':target}
        elif kind=='AllowedToAct':records[target].setdefault('AllowedToAct',[]).append({'ObjectIdentifier':source})
        elif kind=='AllowedToDelegate':records[source].setdefault('AllowedToDelegate',[]).append({'ObjectIdentifier':target})
        elif kind=='HasSession':records[target].setdefault('Sessions',[]).append({'ObjectIdentifier':source})
        else:records[target]['Aces'].append({'PrincipalSID':source,'RightName':kind})
    grouped=defaultdict(list)
    for sid,o in objects.items():grouped[ALLOWED_KINDS[o['type']]].append(records[sid])
    output_path=Path(output_path)
    output_path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output_path,'w',compression=zipfile.ZIP_DEFLATED) as zip_out:
        for kind,records_in_kind in sorted(grouped.items()):
            zip_out.writestr(f'generic_{kind}.json',json.dumps({'meta':{'type':kind},'data':records_in_kind},ensure_ascii=False))
    return {'format':'Generic JSON','objects':len(objects),'unique_ids':len(objects),
            'relationship_entries':len(edges),'sections':{k:len(v) for k,v in grouped.items()},
            'warnings':['Only listed relationship types affect reachability. Other valid relation names are retained for dictionary review but are not interpreted or traversed.']}

def prepare_input(path,converted_path):
    path=Path(path).expanduser().resolve()
    if not path.is_file():raise ImportValidationError('Selected input file does not exist.')
    if path.stat().st_size>MAX_UPLOAD_BYTES:raise ImportValidationError('Input exceeds 25 MB limit.')
    if path.suffix.lower()=='.zip':
        return path,inspect_bloodhound(path)
    if path.suffix.lower()=='.json':
        doc=_read_json(path.read_bytes(),path.name)
        if isinstance(doc,dict) and isinstance(doc.get('data'),list):
            raise ImportValidationError('Single BloodHound JSON files are not accepted: export all related JSON files as a ZIP.')
        preview=generic_to_zip(doc,converted_path)
        return Path(converted_path),preview
    raise ImportValidationError('Only .json (generic) and .zip (BloodHound) files are supported.')
