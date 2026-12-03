# Design alternatives and evaluation notes — Group D

## Refined question
**Why does the selected identity have a modeled path to a privileged target, which relationship types make it possible, and does a hypothetical record removal eliminate or reroute the path?**

## Main views and the separate questions they answer

| Final view | Analytical question | Visual encoding and interaction | Limitation |
|---|---|---|---|
| Attack-path node-link network | How exactly is a selected account connected to the privileged target? | Nodes=objects; directed labeled edges=relationship types; path layers and selection for detail | Crowding; only up to three simple paths per selected account shown |
| Reachability matrix | Which accounts reach which indexed targets? | Rows=accounts; columns=targets; colored cell=reachable; cell-click opens the path view | No intermediate steps; shown rows are a sample |
| Before/after simulation | Does removing one relationship record alter the selected exposure? | Linked position-preserving diagrams, arrows and reachability comparison table | Model-only; not proof that an actual security change will break an exploit chain |

## Evaluated alternatives

| Alternative | What it reveals | Why it is less suitable as the primary view | Retained artifacts |
|---|---|---|---|
| Parallel Coordinates | Patterns in targets reached, shortest path and outgoing connections | Crossing lines and no explicit explanation of path edges | `alternatives.py`, generated HTML, input ZIP |
| Sunburst | Containment hierarchy under domains and directory containers | Contains-directory hierarchy ≠ permission traversal; cannot represent general crosslinks | `alternatives.py`, generated HTML, input ZIP |
| Radial layout (supporting mode) | Objects around the target grouped by hop distance | Crowding with many neighbors; less suitable for stepwise path tracing | `visual_modes.py`, available within application |

**Decision rationale:** The main solution combines complementary graphical representations because a single chart cannot clearly answer why, who, and what changes. Alternative views are preserved separately for inspection and criticism, not presented as superior for the main task.

## Theory from the course
- **Lecture 2/3:** Meaningful graph labels, readable color encoding, explanatory legends and interactive selection.
- **Lecture 4:** Linked brushing (select a matrix cell and update the network), parallel coordinates as an alternative.
- **Lecture 6:** Node/link semantics, directed graphs, layouts and matrices.
- **Lecture 7:** Directory hierarchy, radial layout, Sunburst alternative and its limitations.
- **Lecture 8:** Overview and detail — matrix overview plus detailed path; navigation for larger graphs.
- **Lecture 9:** Focus+Context — clicking a node highlights nearby relevant objects and dims the rest.

## Evaluation to perform on the presentation laptop
Use at least three reproducible tasks with the same input dataset and measure success, actions needed, and clarity:

1. **Path explanation:** Trace a user to Domain Admins and list the relationship types used. Compare node-link, parallel-coordinates and Sunburst. Expected observation: only node-link explicitly exposes the steps.
2. **Reachability overview:** Find two accounts that can reach one target. Compare matrix with graph and parallel-coordinates. Expected observation: the matrix answers membership of the reachable set quickly but requires the network for explanation.
3. **Simulation:** Remove record 2618 and explain changes to selected-account reachability and population-wide reachable account-target pairs. Check the result against the before/after table and graph-engine tests.

These are **evaluation plans**, not completed user-study claims. Record measured results if an evaluation is actually conducted. Do not invent task-completion times or user preferences.

## Required individual contribution details
Add accurate team-member responsibilities to the final slide. Do not invent a division of work: confirm responsibilities with your teammate.
