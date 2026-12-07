# Identity Relationship and Attack Path Explorer
25-minute presentation and live demonstration | Eric Amoah Dampson | IFSC 54503 Information Visualization

## Before recording
Extract the project and follow SUBMISSION_README.md. Start the application locally at http://127.0.0.1:8050, or use the hosted link at https://identity-relationship-attack-path.onrender.com/. Use the bundled BloodHound sample only. Open the slides, the two alternatives, and the files named in the code section. Show your face for at least the first minute. Present as if speaking live; demonstrate the running program. Submit the source ZIP, slides and recorded video according to the course instructions.

## 0:00–1:30 | Slides 1–2 — Introduction and criteria
Good morning Professor Tudoreanu. My name is Eric Amoah Dampson. My project is Identity Relationship and Attack Path Explorer. The problem is understanding complicated connections between users, groups, computers and other directory objects. I want to discover related identities, understand how accounts reach important targets, compare accounts, and see what happens when permissions are removed. I will discuss the task, data difficulty, visualization theory, alternatives, coding difficulty and how the design fits the task. I will also demonstrate the working program.

## 1:30–3:30 | Slides 3–4 — Task definition
Imagine a school. A student has a key to one room, and a teacher has keys to several rooms. In a computer system, a permission is like a key. One account can belong to a group, and that group can have access to another group. Every connection is a hop.
The network shows the relationships and their direction. The matrix compares accounts across important targets, and the comparison view shows the effect of permission changes. Target-centered exploration helps me discover additional related objects.

## 3:30–6:00 | Slides 5–6 — Data difficulty and processing
Show slide 5: 1,472 indexed objects, 11,935 relationship records and 5,581 distinct directed pairs used for path analysis. The source has repeated identifiers, which are consolidated. Show `presentation/bloodhound_source_excerpt.json`, which contains selected fields from the BloodHound ZIP.
- Lines 15–21: Alice's name, domain and unique identifier. Point to line 17. This identifier distinguishes Alice from another person with a similar name.
- Lines 2–13: SUBDAS group membership. Point to line 10, which matches Alice's identifier on line 17. This tells the program Alice belongs to SUBDAS.
- Lines 23–48: Domain Admins at GHOST.CORP. Point to lines 31, 37 and 43: the same principal appears three times, with WriteDacl, WriteOwner and GenericWrite. These separate records support the same directed connection.
Show data_engine.py lines 10–22, highlight line 15 (json.loads reads JSON); lines 25–34, highlight line 31 (membership record); lines 44–56, highlight line 52 (stores each exact relationship). The program retains the individual records and uses a simpler directed graph to compute paths. This allows us to remove a permission record without accidentally removing a connection that is still supported.

## 6:00–9:00 | Slides 7–8 — Visualization theory
A node-link diagram uses circles and lines. Node color and shape represent object type; arrows show the direction of relationships. Position helps us read the sequence. Details on demand means hovering or clicking shows the actual object or permission without covering the picture with text. Clicking a matrix cell opens the relevant path; this is linked interaction. In the simulation, keeping objects in the same positions allows me to concentrate on changes rather than searching for objects that moved.
The target-centered view uses distance from the center to represent hops. Object color identifies type. Clicking an object highlights a directed route to the center.

## 9:00–11:00 | Slides 9–11 — Path, matrix and simulation
The network shows why a route exists. The matrix compares which accounts reach a target and how many steps they need. The before and after views show what changes when individual records are excluded. Thick blue lines mark a selected surviving route; lighter lines show other connections. Amber dotted lines indicate remaining records still support a connection. Red dashed lines identify removed connections. Hovering reveals evidence. Together they support a decision about which relationships to review.

## 11:00–13:15 | Slides 12–15 — Alternatives and relationship discovery
Open Parallel Coordinates: each line is an account and the axes compare reachability, outgoing connections and path measurements. It is useful for comparison but does not explain the route. Open Sunburst: rings show containment and help explain directory structure, but cross-branch relationships are difficult to represent in a hierarchy. These are the evaluated alternatives.
The network has three modes: attack paths, AD hierarchy and target-centered exploration. The hierarchy shows placement. Target-centered exploration shows incoming relationships around the active center.
PassViz by Parker, Yuan and Li (IEEE VizSec 2023, Section 3.4.2, DOI 10.1109/VIZSEC60606.2023.00011) inspired the overview and detailed exploration approach. I apply that idea to directory relationships: choose a target, expand the view and inspect a specific route.

## 13:15–15:45 | Slide 16 — Coding difficulty
Show the following source ranges; explain only the highlighted line in each:
- data_engine.py 113–127, line 119: finds routes in increasing length. This helps the analyst compare short alternatives.
- data_engine.py 64–84, line 83: removes only connections without any remaining supporting records.
- app.py 146–151, line 151: computes the paths for each selected account and each selected target.
- visual_modes.py 67–96, line 71: calculates incoming hop distances from the center. Line 91 finds a route for each displayed object.
- app.py 816–829: chooses one active center and adds a discovered user to the main investigation.
- app.py 974–1026, line 1009: highlights the entire shortest displayed path to the active center.
- simulation_views.py 174–214, line 198: excludes selected records when listing remaining permissions.
Python performs the analysis; NetworkX computes graph relationships; Dash connects user selections to the visualization; Cytoscape draws nodes and links; Plotly displays the matrix and comparison.

## 15:45–16:30 | Slides 17–18 — Evaluation and contribution
I checked the results against actual records in the bundled dataset. I tested target filters and hop distances, shortest routes, changes to individual permissions, and the links between views. I integrated the data processing, interaction, graph layouts, target-centered exploration, matrix, comparison and documentation. The program helps an analyst decide what to review.

## 16:30–24:00 | Slide 19 — Running program
Use All domains and target DOMAIN ADMINS@GHOST.CORP. No upload is needed.

### 16:30–17:35 | Attack paths and matrix
Select ALICE@PHANTOM.CORP, BM@WRAITH.CORP, BH@GHOST.CORP and BOB@PHANTOM.CORP. The matrix (Selected accounts / Selected targets) should show 4, 5, 1 and — respectively. Click Alice's cell. Follow Alice → SUBDAS@PHANTOM.CORP → DOMAIN ADMINS@PHANTOM.CORP → ENTERPRISE ADMINS@PHANTOM.CORP → DOMAIN ADMINS@GHOST.CORP. Hover the last edge. Records #4810 WriteDacl, #4811 WriteOwner and #4812 GenericWrite support this connection.
Say: These three records connect the same two groups. The matrix helps compare accounts; clicking opens the path behind the number.

### 17:35–18:30 | Hierarchy and target-centered exploration
Choose Network view → AD hierarchy tree. Explain containment: domains, OUs and their objects. Choose Target-centered exploration, center DOMAIN ADMINS@GHOST.CORP, Object type User, Permission All. Change Max hops from 1 to 2 to 3 to 4: expect 4, 6, 20 and 21 matching users. Click BH at 1 hop. At 4 hops click Alice; the highlighted route connects her to the center. Click Investigate selected account, which adds Alice and switches to Attack paths.

### 18:30–20:15 | Multiple targets
Select DOMAIN ADMINS@GHOST.CORP and DOMAIN ADMINS@PHANTOM.CORP. Select Alice, BM, BH and Bob. Open Reachability matrix with Selected accounts and Selected targets. Expected cells:

| Account | GHOST | PHANTOM |
|---|---:|---:|
| Alice | 4 | 2 |
| BM | 5 | 4 |
| BH | 1 | — |
| Bob | — | — |

Say: Alice and BM can reach both targets. BH can reach only the Ghost target. I can compare these relationships and focus on a specific pair by clicking its cell. Return to the network and select both targets again to see their shared intermediate groups. In Target-centered exploration, use Center target to switch between the two. Then choose only Ghost for the following simulation.

### 20:15–23:15 | Multi-record simulation
Select Alice and BH (optionally BM as the third account). Target remains DOMAIN ADMINS@GHOST.CORP. Open Before / after simulation. Use All records and search exact IDs if needed.
1. Select #4810 and #4811; simulate. Alice stays at 4 hops, BH at 1. #4812 remains, so amber dots indicate retained support. Hover the changed edge.
2. Restore and clear selection. Select #4810, #4811 and #4812; simulate. Alice changes from 4 to 5 hops (alternative via ADMINISTRATORS@GHOST.CORP), BH stays at 1. The direct group-to-group connection is removed, but another route remains.
3. Restore and clear selection. Select the same three records plus #4816 (BH membership). Simulate. Alice retains 5 hops, BH loses its modeled route. If BM was selected, it changes from 5 to 6 hops. With all four records still selected, choose both targets and all four accounts, then simulate again. The overall impact is 5 → 4 reachable account-target pairs. Choose the target-specific route from the dropdown to see its before/after graph. Restore.
Say: The first change removes two records but the connection remains. The second removes all three records for that connection, and a different route becomes visible. The third affects BH's direct membership as well. This is why the analyst needs to check the result of several changes together.

### 23:15–24:00 | Dictionary
Open the standalone permission dictionary. Search WriteDacl, GenericWrite, MemberOf and Enroll. Read one example and explain that the dictionary helps someone understand the permission before reviewing the record. Restore the original state.

## 24:00–25:00 | Slide 20 — Conclusion
My application helps an analyst discover related objects, trace access paths, compare accounts and targets, and test permission changes. Each view supports a different part of the investigation and helps the analyst decide which relationships to review. Thank you.

## Reference
Parker, S., Yuan, H., & Li, S. (2023). PassViz: An Interactive Visualisation System for Analysing Leaked Passwords. IEEE Symposium on Visualization for Cyber Security (VizSec). DOI: 10.1109/VIZSEC60606.2023.00011.
