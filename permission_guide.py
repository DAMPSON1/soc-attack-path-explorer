"""Plain-language definitions for permission relationships in the explorer."""

PERMISSIONS = {
    "MemberOf": ("Group membership", "The account or group belongs to another group and may receive its access.", "An approved employee joins a support group.", "Group owners or delegated membership administrators."),
    "GenericAll": ("Broad object control", "Extensive control of a directory object, depending on its type.", "An identity administrator manages an assigned directory object.", "Only trusted administrators or service identities that require broad control."),
    "GenericWrite": ("Change object properties", "May modify supported properties of a destination object.", "A delegated administrator updates approved user attributes.", "Roles specifically authorized to manage the required attributes."),
    "WriteDacl": ("Change who has access", "Can modify the object's access-control list: rules defining who may do what.", "An identity administrator grants an approved group access to a directory object.", "Directory or identity administrators with documented permission-management responsibilities."),
    "WriteOwner": ("Change object owner", "Can modify ownership of an object, which may affect who can change access rules.", "A directory administrator transfers ownership during approved recovery.", "Authorized directory administrators responsible for ownership changes."),
    "Owns": ("Object ownership", "Indicates ownership, which can give an account the ability to change access permissions.", "A designated owner manages the access rules of an assigned object.", "The accountable object owner and authorized administration roles."),
    "AddMember": ("Add group members", "Can add another identity to the destination group.", "A team owner adds an approved employee to a project access group.", "Approved group owners or delegated membership administrators."),
    "AddSelf": ("Join a group", "May allow an identity to add itself to the destination group.", "A staff member joins an authorized self-service distribution group.", "Only identities eligible under the group's membership policy."),
    "ForceChangePassword": ("Reset another password", "Can reset a destination account's password, subject to directory controls.", "Support personnel reset a verified employee's account password.", "Approved identity support staff and account administrators."),
    "AllExtendedRights": ("Extended directory operations", "Grants additional directory operations whose meaning depends on the object.", "An authorized directory service performs an approved extended operation.", "Only roles that demonstrably need the specific operation."),
    "GetChanges": ("Read directory changes", "Replication-related right that is meaningful in combination with other rights.", "A synchronization service reads permitted changes.", "Approved domain synchronization services and administrators."),
    "GetChangesAll": ("Read sensitive directory changes", "Replication-related right that can allow sensitive directory data access in context.", "An authorized domain service synchronizes protected directory changes.", "Authorized replication services and domain administrators."),
    "DCSync": ("Replication capability", "Represents modeled directory replication permissions, not proof of an actual operation.", "A domain service participates in approved directory replication.", "Authorized replication and domain-administration identities."),
    "AllowedToAct": ("Resource-based delegation", "The source is permitted to act on behalf of identities toward a destination resource.", "A managed application uses approved delegation to a service.", "Authorized application and directory administrators."),
    "AllowedToDelegate": ("Service delegation", "A service identity is configured to delegate access to permitted services.", "An approved web service accesses a back-end using delegated identity.", "Restricted service identities with reviewed delegation scope."),
    "AdminTo": ("Computer administration", "The identity has modeled administrative access to a computer.", "Endpoint support staff installs an authorized system update.", "Assigned endpoint or server administrators."),
    "CanRDP": ("Remote desktop access", "The identity may be permitted to connect with Remote Desktop, subject to controls.", "Support staff connects to an approved workstation.", "Staff authorized for remote administration of that device."),
    "ExecuteDCOM": ("Remote component permissions", "Models remote component activation or execution permissions.", "An enterprise management service invokes an approved server component.", "Authorized system and application administration services."),
    "HasSession": ("Observed user session", "A session relationship is observed; it is not itself an access grant.", "A technician is signed in on a managed workstation.", "Session hygiene is reviewed; there is no permission to assign here."),
    "ReadLAPSPassword": ("Read managed local password", "Can retrieve a computer's managed local administrator password when applicable.", "Authorized recovery staff retrieves a managed password using an audited process.", "Approved endpoint recovery and administration staff."),
    "ReadGMSAPassword": ("Read service-account credential", "Can obtain password material for a group managed service account.", "An authorized host retrieves credentials for its configured service account.", "The designated hosts and administrators for that managed service."),
    "WriteSPN": ("Change service names", "Can modify service principal name attributes on an account.", "An application administrator registers an approved service name.", "Authorized application and directory administrators."),
    "AddKeyCredentialLink": ("Modify key credentials", "Can change supported key-credential links on a directory object.", "An approved device-registration workflow writes authorized credential links.", "Approved device-registration and identity administration roles."),
}

def describe(permission):
    return PERMISSIONS.get(permission, (
        "Relationship type",
        "Interpret this relationship in the context of its source and destination objects.",
        "Inspect the selected directory objects and record evidence before drawing conclusions.",
        "Ask the relevant identity or directory-service owner about authorization."
    ))
