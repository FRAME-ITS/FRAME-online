---
version: 5.2
repository_url: ../uml_models/frame_repository/index.htm
metamodel_url: ../uml_models/frame_metamodel/index.htm
---

# FRAME Architecture version 5

!!! info "Current version"

    FRAME version 5 is published as a model for Enterprise Architect. You can also [browse it online](browse-online.md) without installing anything.

| Release | File to download | Enterprise Architect | FRAME technology (toolbox) | Import the toolbox? |
|---|---|---|---|---|
| **5.3** (in preparation) | `.qea` | 16.1 or later | V1.3, stored in the model; also attached to the release as XML | no |
| **5.2** (current) | `.qea` | 16 or later | stored in the model | no – the model opens with its toolbox |
| **5.1.1** | `.eapx` (EA 15.2 or older), `.qea` (EA 16 or later), `.xmi` (exchange) | see file | Toolbox V1.0 | yes – import V1.0 (see below) |

To use the FRAME toolbox in another Enterprise Architect project, wait for the XML file of the FRAME technology V1.3 attached to release 5.3; Toolbox V1.0 does not match the model of release 5.2.

## FRAME Tool

The following sections contain the versions of the FRAME Tool for download. The tool is an Enterprise Architect model with the __FRAME repository__ (1), __FRAME Meta model__ (2), and selected __Reference Architectures__. 
{ .annotate }

1.	The FRAME Repository is a library of User Needs and functions, grouped into nine Functional Areas that cover the whole of road-based ITS. It is used in the first phase of creating a specific architecture: based on the stakeholders' aspirations, the architect selects the User Needs that fulfil them and follows them to the functionality.

2.	The FRAME Meta-model defines the building blocks of FRAME version 5. It has a different structure than the final views of the architecture, it structures the FRAME artefacts into five sections. The first four sections develop from a high-level perspective down to more technical details of the service. The last layer contains artefacts, which are relevant for all sections. 

	The sections are __Motivational Layer__, __Business Layer__, __Application Layer__, __Data Layer__ and __External__

!!! note "Release 5.3 in preparation"

	Release 5.3 corrects the relationships of the FRAME Repository, includes the FRAME technology (toolbox) V1.3 in the model and comes with an updated User Guide and Installation Guide. Progress: [pull request #95](https://github.com/FRAME-ITS/FRAME/pull/95).

### FRAME_Architecture Tool V5.2 (model of 21.01.2025, published on GitHub 07.11.2026)

??? notes "contents and changelog"

	FRAME_Architecture Tool V5.2 contains the FRAME Meta-model, the FRAME Repository and the NAP, National Body, eCall, Safe and Secure Truck Parking and C-ITS Reference Architectures.

	Changes to V5.2: NAP Reference Architecture extended with the results of NAPCORE; National Body Reference Architecture added; NAP data flows of the FRAME Repository aligned with it; definitions of the Meta-model revised; Safety & Security package (PASSPORT) added. Full list of changes: see the release.

#### Download

 - download [**full FRAME tool** in qea format](https://github.com/FRAME-ITS/FRAME/releases/download/v5.2.0/FRAME_Architecture_Tool_V5.2.qea.zip) (Enterprise Architect 16 or later) – [release v5.2.0](https://github.com/FRAME-ITS/FRAME/releases/tag/v5.2.0)

### FRAME_Architecture Tool V5.1.1 (rel. 14.12.2022)

??? notes "contents and changelog"

	FRAME_Architecture Tool V5.1.1 contains the following packages: FRAME Meta-model, FRAME Repository, NAP Reference Architecture and eCall Reference Architecture, Safe and Secure Truck parking Reference Architecture, and C-ITS Reference Architecture.

	Changes to V5.1.1 are: Addition of Safe and Secure Truck parking Reference Architecture, and C-ITS Reference Architecture.

#### Full tool downloads

 - all files of this version are attached to the [GitHub release v5.1.1](https://github.com/FRAME-ITS/FRAME/releases/tag/v5.1.1)
 - download [**full FRAME tool** in eapx format](https://github.com/FRAME-ITS/FRAME/releases/download/v5.1.1/FRAME_Architecture_Tool_V5.1.1.eapx.zip) (Enterprise Architect 15.2 or older), [qea format](https://github.com/FRAME-ITS/FRAME/releases/download/v5.1.1/FRAME_Architecture_Tool_V5.1.1.qea.zip) (Enterprise Architect 16 or later) or in [xmi format](https://github.com/FRAME-ITS/FRAME/releases/download/v5.1.1/FRAME_Architecture_Tool_V5.1.1.xmi.zip) (exchange)
 
#### Partial downloads
 
 - the model packages (meta-model, repository, reference architectures) as separate XML files: [releases/5.1.1](https://github.com/FRAME-ITS/FRAME/tree/master/releases/5.1.1)

<div class="grid cards" markdown>

- :fontawesome-brands-markdown: Explore the __FRAME Meta-model__ of release 5.1.1 online [:octicons-arrow-right-24:]({{page.meta.metamodel_url}})
- :material-format-font: Browse the __FRAME Repository__ of release 5.1.1 online [:octicons-arrow-right-24:]({{page.meta.repository_url}})

</div>


## FRAME Toolbox

The Toolbox is an Enterprise Architect MDG technology for modelling with FRAME-specific elements. It contains the stereotypes, scripts and element types used in FRAME. Release 5.1.1 needs Toolbox V1.0 (import it via *Specialize → Publish Technology → Import MDG Technology*). Release 5.2 has the technology stored in the model. From release 5.3 the FRAME technology V1.3 is stored in the model and also attached to the release as an XML file for other projects.

### FRAME Toolbox V1.0 (rel. 05.10.2020)

??? notes "contents and changelog"

	Contains xml files defining object types used for modelling architecture and reporting templates.
	
	Changes to V1.0: final version as of 2021 (end of project FRAME-NEXT).

#### Toolbox downloads

 - download [**FRAME toolbox** in xml format](https://github.com/FRAME-ITS/FRAME/releases/download/v5.1.1/FRAME_Toolbox_V1.0.zip)
 