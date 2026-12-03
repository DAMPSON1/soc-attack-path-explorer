"""Local-only dataset chooser. It never sends data to a remote service."""
import os
import sys
import subprocess
import tempfile
from pathlib import Path
from data_import import prepare_input, ImportValidationError
from data_engine import load_data, candidates, summary

HERE=Path(__file__).resolve().parent
SAMPLE=HERE/'ad_sampledata.zip'

def choose_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root=tk.Tk();root.withdraw();root.attributes('-topmost',True)
        name=filedialog.askopenfilename(title='Select local BloodHound ZIP or generic JSON',
            filetypes=[('Supported JSON and ZIP','*.json *.zip'),('JSON','*.json'),('ZIP','*.zip')])
        root.destroy()
        return name
    except Exception as exc:
        print(f'File picker unavailable ({exc}). Type full local file path instead:')
        return input('File path: ').strip().strip('"')

def main():
    if os.environ.get('SOC_CLOUD_MODE')=='1':
        print('Cloud mode is sample-data-only.');selected=SAMPLE
    else:
        print('\nSOC ATTACK PATH EXPLORER — LOCAL DATA SOURCE\n')
        print('1. Built-in synthetic sample (recommended for course testing)')
        print('2. Import a local BloodHound JSON ZIP or generic JSON file')
        choice=input('Choose 1 or 2 [1]: ').strip() or '1'
        if choice not in {'1','2'}:raise ImportValidationError('Choose 1 or 2.')
        selected=SAMPLE if choice=='1' else choose_file()
        if not selected:print('Selection canceled.');return 0
    try:
        tempdir=tempfile.TemporaryDirectory(prefix='soc_import_')
        converted=Path(tempdir.name)/'validated_generic_data.zip'
        prepared,preview=prepare_input(selected,converted)
        data=load_data(prepared)
        users,targets=candidates(data)
        info=summary(data)
        print('\nDATA VALIDATION / PREVIEW')
        print('Source format:',preview['format'])
        print('Objects:',preview['objects'],'  Records:',info['raw_objects'])
        print('Relationship entries:',preview['relationship_entries'])
        print('Graph pairs:',info['traversable_links'])
        print('Indexed users:',len(users),'  Recognized privileged targets:',len(targets))
        print('Sections:',preview['sections'])
        for w in preview['warnings']:print('NOTICE:',w)
        if not users:raise ImportValidationError('No User objects. This dataset cannot support account investigation.')
        if not targets:raise ImportValidationError('No privileged target group recognized. Name a Group DOMAIN ADMINS@<domain> or ENTERPRISE ADMINS@<domain>.')
        if not info['traversable_links']:raise ImportValidationError('No supported directed relationships available for path analysis.')
        if os.environ.get('SOC_CLOUD_MODE')!='1':
            if input('\nStart dashboard using this dataset? [y/N]: ').strip().lower() not in {'y','yes'}:
                print('Canceled; original sample was not changed.');return 0
        env=os.environ.copy();env['BLOODHOUND_ZIP']=str(prepared)
        print('\nDashboard should open at http://127.0.0.1:8050')
        print('To exit, press Ctrl+C in this command window.\n')
        try:
            return subprocess.call([sys.executable,str(HERE/'app.py')],env=env,cwd=HERE)
        finally:
            tempdir.cleanup()
    except (ImportValidationError,ValueError, OSError, EOFError) as exc:
        print('\nIMPORT REJECTED:',exc)
        print('No active dataset was replaced. Review GENERIC_JSON_FORMAT.md.')
        return 2

if __name__=='__main__':sys.exit(main())
