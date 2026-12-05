---
version: 4.1
repository_url: ../uml_models/frame_repository_v4/index.htm
---

# FRAME Architecture version 4

!!! warning

    This Version is not supported any more!!


## FRAME Tool

The following section contains the FRAME Tool of version 4 for download. The tool is a Windows application with a database. 

### FRAME_Architecture Tool V4.1 (rel. 30.8.2011)

??? notes "contents and changelog"

	FRAME_Architecture Tool V4.1 adds Cooperative Systems services and applications developed by the COOPERS, CVIS and SAFESPOT FP6 Integrated Projects.  This extension now brings the total number of principal Functional Areas supported by the FRAME Architecture to nine.
	
	Changes to V4.1 are: addition of C-ITS Functionality.

#### FRAME Browsing tool v4.1 download

 - download the [**FRAME Browsing Tool v4.1** (2011)](../assets/tools/Browsing_Tool-30082011.zip)
 
<div class="grid cards" markdown>

- :fontawesome-brands-markdown: Browse __FRAME Architecture v4__ online [:octicons-arrow-right-24:]({{page.meta.repository_url}})

</div>


## FRAME Selection Tool

The FRAME Selection Tool supported the creation of ITS architectures from FRAME Architecture version 4: the team selects User Needs, the tool leads to the related parts of the Functional View and checks the logical consistency of the selection.

 - download [**FRAME Selection Tool**](../assets/tools/FRAME-Selection-Tool.zip) and its [**database**](../assets/tools/FRAME-Selection-Tool-database.zip)
 - [User Manual](../assets/docs/manuals/Selection-Tool-User-Manual-02.pdf) and [Reference Manual](../assets/docs/manuals/selection-tool-reference-manual.pdf)

??? note "How the Selection Tool supported the methodology"

    The Tool does not perform any selections automatically, but it does support the architecture team in its use of the methodology in the following ways.

     - The team selects those User Needs that reflect the Stakeholder Aspirations.
     - The tool will then guide the architecture team to those parts of the Functional View that help to satisfy those User Needs.
     - The FRAME Architecture does not claim to satisfy every possible ITS User Need, and in some circumstances it may be necessary to add extra User Needs and Functional View elements to the Selection Tool data base.
     - Since the mapping from User Needs to Functions is not an exact science, the tool will probably report some logical inconsistencies after the first pass (e.g. a data flow with only the function at one end selected). The team can then select further elements, or deselect some of those already selected, until there are no logical consistency errors, and they are satisfied that their selection fully represents the Functional View needed to satisfy the Stakeholder Aspirations.
     - Once a Functional View is considered acceptable, it can be used as the basis for one or more Physical Views. The architecture team does this by allocating functions and data stores to individual sub-systems, and to modules within them if required. Modules are used to partition the functionality in sub-systems so that, for example, the functionality for traffic management can be separated from that for parking management.
     - Once a Physical View has been completed one of the reports available from the Selection Tool can be used to provide the starting point for an analysis of the Physical Data Flows. This leads to the creation of the Communications View, which shows the characteristics of the links required between each of the sub-systems and modules, plus those with the Terminators.
     - An Organisational View can also be created from a Functional View.
     - The Tool permits more than one Physical and/or Organisational View to be created from a Functional View so that the advantages and disadvantages of different component configurations, physical locations and deployment scenarios can be explored.

    Thus, although the Selection Tool does not have any intelligence to make decisions on behalf of the architecture team, it does perform much of the detailed work of recording all the decisions taken by them. Experience has shown that it is not normally necessary to produce a Data Flow Diagram of the Function View since all the information required to produce a Physical View is held within the data base.
