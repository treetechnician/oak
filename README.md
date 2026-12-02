# In-House Audit Trail

An in-house audit trail for a CentOS-based prototype lab instrument whose vendor software has none (21 CFR Part 11, §11.10(e)). It uses Linux’s built-in audit system (auditd) plus one daily archive job, and a read-only viewer for reviewers. A working prototype runs on Pop!_OS 24.04.

**Private repository.** These documents describe a work system. Keep the repository private.

## Directory

| | Item | What it is |
| --- | --- | --- |
| 📄 | [Design plan](design-plan/design-plan.md) | The design: what is recorded, the daily archive, manifest and anchors, records to order, and the settings that prevent audit data loss |
| 📊 | [Slide deck](slides/README.md) | The 12-slide proposal for the team, shown as images with speaker notes |
| 🖼️ | [Screenshots](screenshots/) | The audit trail viewer running on the prototype |

<!-- To add an item: put its files in a new folder and add one row to the table above. -->

## Screenshots

![Audit trail viewer, screenshot 1](screenshots/screenshot-1.png)
*[Caption for screenshot 1]*

![Audit trail viewer, screenshot 2](screenshots/screenshot-2.png)
*[Caption for screenshot 2]*

## Where the masters live

The design plan and slides are edited in the owner’s Claude account, which only the owner can open. This repository holds a copy as of each commit.
