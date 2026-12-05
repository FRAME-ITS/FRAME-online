# Browse FRAME online

You can look at the FRAME model in your web browser, without installing Enterprise Architect.

!!! example "New: FRAME 5.3 model pages (preview)"

    [The FRAME 5.3 model](5.3/index.md) (all Functional Areas F1 to F9, preview of release 5.3) is available as website pages generated directly from the model: every function, data flow, data store, terminator and User Need has its own page with a stable address, the functions and User Needs can be browsed in the left menu like in the Enterprise Architect browser, the data flows are listed with their source and destination, and the website search finds them.

<div class="grid cards" markdown>

-   :material-file-tree:{ .lg .middle } __FRAME Repository__

    ---

    All User Needs and the Functional View: Functional Areas, functions, data flows, data stores and terminators (release 5.2, Enterprise Architect HTML report).

    [:octicons-arrow-right-24: Open the Repository browser](../uml_models/frame_repository/index.htm)

-   :material-shape-outline:{ .lg .middle } __FRAME Meta-model__

    ---

    The building blocks of a FRAME architecture and the relationships allowed between them (release 5.1.1).

    [:octicons-arrow-right-24: Open the Meta-model explorer](../uml_models/frame_metamodel/index.htm)

-   :material-sitemap:{ .lg .middle } __NAP and National Body Reference Architectures__

    ---

    All views of the reference architectures maintained by NAPCORE (opens the NAPCORE website; JavaScript required).

    [:octicons-arrow-right-24: NAP](https://napcore.github.io/Reference-Architectures-website/uml/nap_architecture) · [National Body](https://napcore.github.io/Reference-Architectures-website/uml/nb_architecture)

</div>

!!! warning "Version"

    The online Repository shows **release 5.2**, the current download (see [Release history](../releases.md)); the Meta-model explorer still shows release 5.1.1. Release 5.3 can already be browsed as [website pages](5.3/index.md) (preview). The eCall, Safe and Secure Truck Parking and C-ITS reference architectures are available only in the [FRAME Architecture Tool](frame-architecture-5.md).

## How to find your way

 - **User Needs** are in the package *FRAME User Needs*, grouped by topic (e.g. *7 Traffic Management*). Each User Need links to the functions that serve it («Servedby»).
 - **Functions** are in *Frame Functional View → Functionality*, one package per Functional Area (F1 to F9). A Functional Area is divided into High-Level Functions (e.g. *F3.1.1*) and finally Low-Level Functions (e.g. *F3.1.1.14*), which carry the description and the data flows.
 - **Data flows** connect functions, data stores and terminators. Their names start with the short code (mnemonic) of the source and the destination, e.g. *fors.utms-…* is a flow **from** the Terminator *Other Related System – Urban Traffic Management System*.
 - **Terminators** – the people, systems and things outside the architecture – are in *Terminators & Terminator Diagrams*.
 - The diagrams (Data Flow Diagrams, Functional Trees) are listed on the package pages; the Context Diagram shows FRAME as one box surrounded by all terminators.

The labels «IN» and «OUT» at a data flow are read from the point of view of the **flow**: the producer is linked to the flow by «IN» (data goes into the flow), the flow to the consumer by «OUT». A proposal to read them from the point of view of the functions instead is being discussed ([#69](https://github.com/FRAME-ITS/FRAME/issues/69)).

Unknown terms: see the [Glossary](../getting-started/glossary.md).
