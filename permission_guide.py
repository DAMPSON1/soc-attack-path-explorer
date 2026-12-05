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
    "ReadProperty": ("Read object information", "Allows reading permitted attributes on a directory object.", "A support technician looks up a user's department.", "An application reads a group's description.", "Approved helpdesk and application identities that need the information."),
    "WriteProperty": ("Change object information", "Allows changing permitted directory attributes, not every property by default.", "An identity administrator updates an employee's office number.", "An approved service updates a managed device attribute.", "Delegated staff responsible for the particular attributes."),
    "ReadControl": ("Inspect permission information", "Allows viewing an object's owner and its access rules.", "An auditor checks which teams can access a group.", "A support administrator reviews the owner of a directory object.", "Authorized reviewers and administrators."),
    "ReadPermissions": ("Inspect access rules", "Allows looking at permissions assigned to an object.", "An auditor reviews who can manage an account.", "A helpdesk administrator checks access before an approved change.", "Authorized auditors, support teams and administrators."),
    "Delete": ("Remove a directory object", "Can delete an object when conditions allow.", "An administrator removes an obsolete test user.", "An approved cleanup process deletes an unused group.", "Delegated directory administrators following change controls."),
    "DeleteTree": ("Remove an object subtree", "Can delete an object together with its child objects.", "A directory administrator removes an obsolete test container.", "A cleanup job retires a temporary organizational branch.", "Highly restricted directory administrators."),
    "CreateChild": ("Create an object inside a container", "Allows creating certain types of child objects.", "An administrator creates a new user in an approved OU.", "A provisioning service creates a managed group.", "Directory provisioning roles limited to the required container and type."),
    "DeleteChild": ("Remove a child object", "Allows deleting certain objects from within a parent container.", "An administrator removes a retired user from a managed OU.", "A delegated operator deletes an outdated test group.", "Authorized administrators within a limited organizational scope."),
    "ListContents": ("List objects within a container", "Allows seeing objects that are inside a directory container.", "An employee directory lists organizational groups.", "A helpdesk tool displays users in a managed OU.", "Users and services with an approved need to browse directory objects."),
    "ListObject": ("See a particular directory object", "Controls whether an object can be listed or seen under relevant directory settings.", "A support tool locates an account by its identifier.", "An administrator checks whether a restricted object exists.", "Approved directory readers and administrators."),
    "Self": ("Perform a permitted self-operation", "Allows certain approved operations that an object may carry out on itself.", "A user updates an allowed self-service attribute.", "An identity performs an approved validated write.", "Identities explicitly allowed the self-service action."),
    "SelfMembership": ("Change own group membership when permitted", "May permit self-service membership changes for a particular group.", "An employee opts into a voluntary announcements group.", "An approved service account joins an allowed application group.", "Members expressly eligible under the group's membership policy."),
    "ExtendedRight": ("Perform a specific advanced operation", "Allows an extra directory operation that must be identified separately.", "A recovery process performs an approved password-reset operation.", "A service performs a defined directory operation for which it was delegated rights.", "Only identities authorized for the exact extended operation."),
    "ControlAccess": ("Use an extended access right", "Allows special directory operations, depending on the extended-right identifier.", "A support operator resets a password with approved delegation.", "A service performs a specific controlled directory operation.", "Roles granted the exact control-access right."),
    "AccessSystemSecurity": ("Read or change audit rules when authorized", "Special access associated with system audit information and the necessary privilege.", "A security administrator reviews object auditing.", "An approved compliance process updates audit settings.", "Security administrators with the necessary privilege."),
    "Read": ("Read permitted object data", "An umbrella label for reading information, depending on what it applies to.", "A directory browser reads allowed user attributes.", "An internal tool reads group names for display.", "Readers and applications with a justified information need."),
    "Write": ("Change permitted object data", "An umbrella label for modification; check the specific attribute or object.", "A provisioning tool updates an authorized account property.", "A directory operator edits an approved container description.", "Delegated editors for precisely defined objects and properties."),
    "GenericRead": ("Broad read access", "Represents a broad collection of read-related rights for the particular object.", "A monitoring tool reads allowed object settings.", "An auditor inspects a directory object's properties.", "Approved read-only roles with a legitimate operational need."),
    "GenericExecute": ("General operation access", "Represents execute-related rights for a type of object, where applicable.", "An approved service accesses an operation supported by its object.", "An administrator runs an allowed object action.", "Authorized roles for that object and supported operation."),
    "WriteAccountRestrictions": ("Change account restrictions", "May modify selected account-control restrictions or attributes.", "An identity service updates an approved computer restriction.", "A delegated administrator changes a permitted account setting.", "Specialized identity and computer administrators."),
    "AddAllowedToAct": ("Set a delegation relationship", "Can change resource-based delegation settings on a supported computer object.", "An application administrator configures an approved service delegation.", "A directory administrator updates a server's delegated access list.", "Only designated administrators of that service or computer."),
    "HasSIDHistory": ("Historical security identifier", "Shows an old identifier associated with an account; it is a relationship, not a simple permission grant.", "A migrated user retains an old domain identifier.", "An auditor investigates a group with historical identifiers.", "There is no right to assign; review identity migration processes."),
    "GPLink": ("Policy link", "Shows where a Group Policy Object is linked in a directory hierarchy.", "A workstation OU has a policy assigned.", "An administrator reviews policies linked to a domain.", "This is a relationship; linking policies should be limited to approved administrators."),
    "Contains": ("Container membership", "Shows an object nested inside a directory container.", "An OU contains employee accounts.", "A domain contains an organizational unit.", "This is a structural relationship, not a permission grant."),
    "ContainedBy": ("Parent container", "Shows which container holds the directory object.", "A user is located in a department OU.", "A computer belongs to a devices OU.", "This is a structural relationship, not a permission grant."),
    "Enroll": ("Request a certificate", "Allows a qualified identity to request a certificate from an issuing service or template.", "An employee requests an approved user certificate.", "A managed computer requests its machine certificate.", "Eligible users and devices under certificate issuance policy."),
    "AutoEnroll": ("Automatically request certificates", "Allows supported identities to receive approved certificates automatically.", "A managed laptop renews its certificate.", "A domain user receives an approved sign-in certificate.", "Only identities eligible for the configured certificate template."),
    "ManageCA": ("Manage certification authority", "Represents an administrative ability over a certificate authority.", "A PKI administrator updates CA configuration.", "A delegated operator performs approved CA maintenance.", "Designated PKI administrators."),
    "ManageCertificates": ("Manage issued certificates", "Allows management of certificate requests or issued certificates.", "An authorized operator reviews a pending certificate request.", "A PKI team revokes a compromised certificate.", "Approved certificate-management personnel."),
    "GoldenCert": ("Certificate-based control relationship", "A modeled certificate-related relationship that depends on PKI configuration.", "An auditor discovers excessive CA administration rights.", "A PKI team reviews certificate issuance exposure.", "Treat as an analysis relationship; detailed capabilities require source validation."),
    "CanPSRemote": ("PowerShell remote connection", "May allow a remote PowerShell session to a computer when other controls allow it.", "An administrator manages a server remotely.", "A support engineer runs an approved maintenance command.", "Authorized system administrators and automation identities."),
    "CanSSH": ("SSH remote connection", "May allow a remote SSH session to an endpoint, subject to configuration.", "An operator connects to an approved Linux server.", "A monitoring service performs a permitted remote check.", "Authorized remote-access staff and service identities."),
    "SQLAdmin": ("Database administration", "Indicates elevated administrative privileges within a database service.", "A database administrator manages a database instance.", "A maintenance account performs approved database configuration.", "Authorized database administrators."),
    "ReadGMSAPassword": ("Read a managed service password", "Can read credential material for a group-managed service account when authorized.", "A designated server retrieves the secret for its service.", "An approved cluster member obtains credentials needed for its service.", "Only hosts and principals configured to use that managed service account."),
    "DumpSMSAPassword": ("Access managed service credentials", "Represents a modeled access path to managed service-account credentials.", "An auditor checks service account credential access.", "An approved service host obtains credentials through its configured mechanism.", "Restrict to explicitly designated hosts and operators."),
    "SyncLAPSPassword": ("Synchronize managed password information", "Indicates access associated with reading or synchronizing managed local administrator password data.", "A privileged password-management service retrieves an approved secret.", "An auditor reviews who can receive password synchronizations.", "Approved recovery and password-management services."),
    "WriteGPLink": ("Modify linked group policy", "Can change where a policy object is linked.", "A domain administrator links an approved desktop policy to an OU.", "An administrator removes an obsolete policy link.", "Delegated Group Policy administrators."),
    "AddMemberToGroup": ("Add a group member", "Represents permission to add identities to a group.", "A group manager adds an approved team member.", "An automation account provisions group membership.", "Delegated group owners and provisioning services."),
    "MemberOfLocalGroup": ("Local group membership", "Shows membership in a local group on a device.", "A technician belongs to a workstation support group.", "A server administrator belongs to an approved local administrators group.", "This is an observed relationship; membership should align with job responsibilities."),
    "CoerceAndRelayNTLMToADCS": ("Modeled certificate-related path", "An analysis edge about an NTLM and certificate-service scenario, not a direct standard directory right.", "An analyst reviews an exported certificate-service exposure.", "A team examines a graph relationship involving authentication services.", "This is a modeled condition; validate source semantics before interpretation."),
}

# A second simple illustration for each established graph relationship.
SECOND_EXAMPLES = {
    "MemberOf": "A managed computer joins a device administration group.",
    "GenericAll": "A delegated service identity manages an assigned computer object.",
    "GenericWrite": "An approved service changes a managed computer's directory attributes.",
    "WriteDacl": "An administrator removes an outdated access rule after a role change.",
    "WriteOwner": "A recovery operator restores an object to its designated owner.",
    "Owns": "A team owner approves access changes to a departmental group.",
    "AddMember": "An automated onboarding process adds a new hire to the right group.",
    "AddSelf": "An approved service joins a self-managed application group.",
    "ForceChangePassword": "An identity administrator resets a locked service account using an authorized procedure.",
    "AllExtendedRights": "A delegated helpdesk role performs an approved password reset.",
    "GetChanges": "A synchronization application reads updates from the directory.",
    "GetChangesAll": "A domain replication service accesses additional permitted directory changes.",
    "DCSync": "A directory administrator reviews which principals have replication rights.",
    "AllowedToAct": "A delegated application identity accesses an approved resource service.",
    "AllowedToDelegate": "An application forwards an authenticated request to an approved back-end service.",
    "AdminTo": "A server administrator installs an approved operating-system patch.",
    "CanRDP": "A technician opens a managed support session to a server.",
    "ExecuteDCOM": "A management service remotely activates its assigned component.",
    "HasSession": "A system administrator has an active login session on a server.",
    "ReadLAPSPassword": "A support engineer retrieves a managed local password during approved recovery.",
    "ReadGMSAPassword": "A configured application server obtains its managed service credential.",
    "WriteSPN": "A delegated service administrator corrects a service principal name.",
    "AddKeyCredentialLink": "An authorized device enrollment service registers a new device key.",
    "ReadProperty": "An HR directory app reads an employee's office location when authorized.",
    "WriteProperty": "A provisioning system corrects an approved contact attribute.",
    "ReadControl": "A group owner checks who can edit an important group.",
    "ReadPermissions": "A support technician confirms that a delegated team has the intended permissions.",
    "Delete": "An administrator deletes a temporary lab computer record after decommissioning.",
    "DeleteTree": "A directory team retires a temporary staging branch and its test objects.",
    "CreateChild": "A provisioning service creates a computer account within its assigned OU.",
    "DeleteChild": "A directory administrator removes an old computer entry from a managed container.",
    "ListContents": "An internal directory app lists teams within a department.",
    "ListObject": "A directory administrator locates a named service account.",
    "Self": "An employee performs a directory action approved for their own account.",
    "SelfMembership": "A user leaves an optional notification group.",
    "ExtendedRight": "An administrator uses a specific approved advanced directory operation.",
    "ControlAccess": "An identity service performs a delegated control operation on an account.",
    "AccessSystemSecurity": "A compliance tool inspects audit rules with the required authorization.",
    "Read": "A reporting service reads approved directory properties for a department.",
    "Write": "An administrator changes an allowed description field on a group.",
    "GenericRead": "An approved support service reads permitted directory attributes.",
    "GenericExecute": "A managed application performs an approved operation on its assigned object.",
    "WriteAccountRestrictions": "An identity administrator changes an approved machine-account restriction.",
    "AddAllowedToAct": "A directory administrator removes obsolete delegation from a retired service.",
    "HasSIDHistory": "A migration team verifies identities kept from a former domain.",
    "GPLink": "A helpdesk investigator checks which policies affect a computer OU.",
    "Contains": "A department OU contains a collection of managed workstations.",
    "ContainedBy": "An application service account is stored in a service-accounts OU.",
    "Enroll": "A managed workstation requests a certificate for approved network access.",
    "AutoEnroll": "An enterprise server receives an updated certificate through the configured policy.",
    "ManageCA": "A designated PKI admin performs an authorized certification authority update.",
    "ManageCertificates": "A certificate operator approves a documented enrollment request.",
    "GoldenCert": "A PKI reviewer examines an unusual CA relationship in a graph export.",
    "CanPSRemote": "An automation identity runs an approved inventory command on a managed host.",
    "CanSSH": "A systems engineer uses an approved remote session for maintenance.",
    "SQLAdmin": "A database operations identity changes an authorized server configuration.",
    "DumpSMSAPassword": "A security reviewer checks which service hosts can access managed credentials.",
    "SyncLAPSPassword": "A recovery system receives approved managed password information.",
    "WriteGPLink": "An administrator unlinks an obsolete policy from a department OU.",
    "AddMemberToGroup": "An onboarding process assigns staff to their approved access group.",
    "MemberOfLocalGroup": "An auditor confirms which device administrators belong to a privileged local group.",
    "CoerceAndRelayNTLMToADCS": "A review team compares the exported relationship with documented certificate-service configurations.",
}

SOURCES = {
    "Microsoft AD access rights": "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584",
    "Microsoft directory rights": "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectoryrights",
    "BloodHound relationship schema": "https://github.com/SpecterOps/BloodHound/blob/main/schemas/valid_edges.json"
}

def dataset_terms(data):
    """Return observed relationship names; do not interpret unfamiliar ones."""
    return {str(edge['relation']) for edge in data.get('edges', [])
            if isinstance(edge.get('relation'), str) and edge['relation']}

def catalog(data=None):
    """Merge established glossary entries with dataset-specific unknown labels."""
    names = set(PERMISSIONS)
    if data is not None:
        names |= dataset_terms(data)
    return sorted(names, key=str.casefold)

def entry(permission, data=None):
    """Structured record. Unknown names remain explicitly unverified."""
    if permission in PERMISSIONS:
        title,meaning,first,who = PERMISSIONS[permission]
        second = SECOND_EXAMPLES.get(permission,
            "Another authorized team could use this right for an approved task involving its assigned object.")
        return {
            "name":permission,"title":title,"meaning":meaning,
            "examples":[first,second],"who":who,
            "status":"explained",
            "seen_in_dataset": data is not None and permission in dataset_terms(data)
        }
    return {
        "name":permission,"title":"Unrecognized dataset relationship",
        "meaning":("This label appears in the imported data, but its exact meaning is not "
                   "verified in this dictionary. Do not assume it grants a particular right."),
        "examples":[],
        "who":"Unknown until the exporting tool or directory owner confirms the relationship.",
        "status":"needs_definition",
        "seen_in_dataset":data is not None and permission in dataset_terms(data)
    }

def describe(permission):
    """Retain the legacy four-field interface for other callers."""
    item=entry(permission)
    return item['title'],item['meaning'],item['examples'][0] if item['examples'] else (
        "Check the source data and vendor documentation."),item['who']
