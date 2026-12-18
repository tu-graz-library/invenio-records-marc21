<!--
SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
SPDX-License-Identifier: MIT
-->

# Invenio-Records-Marc21

Marc21 datamodel

Further documentation is available on
https://invenio-records-marc21.readthedocs.io/



## Install


Choose a version of elasticsearch and a DB, then run:

```console

uv run pip install -e .[all]
```

## Setting Up Statistics


To enable and configure the statistics feature using MARC21 records in Invenio, you need to update your `invenio.cfg` file with specific configurations that integrate MARC21 statistics with Invenio's standard statistics modules.

### Configuration Steps

1. **Import Required Configurations:**

   Before updating the configuration values, ensure that you import the necessary settings from both the `invenio_records_marc21` module and the `invenio_app_rdm` module. Add the following lines to your `invenio.cfg`:

```console

from invenio_records_marc21.config import MARC21_STATS_CELERY_TASKS, MARC21_STATS_EVENTS, MARC21_STATS_AGGREGATIONS, MARC21_STATS_QUERIES
from invenio_app_rdm.config import CELERY_BEAT_SCHEDULE, STATS_EVENTS, STATS_AGGREGATIONS, STATS_QUERIES
```

Update Celery Beat Schedule:

Integrate MARC21-specific scheduled tasks with Invenio's scheduler:


```console
CELERY_BEAT_SCHEDULE.update(MARC21_STATS_CELERY_TASKS)
```

Update Events, Aggregations, and Queries:

Merge MARC21 statistics configurations with the global statistics settings:


```console
STATS_EVENTS.update(MARC21_STATS_EVENTS)
STATS_AGGREGATIONS.update(MARC21_STATS_AGGREGATIONS)
STATS_QUERIES.update(MARC21_STATS_QUERIES)
```

## Features

### custom doi over 024 field in metadata

add the field 024 like `024.7.. $$2 doi $$a 10.0356/894-849-056 $$q tugraz-publisher`. the important part is the `$$q tugraz-publisher` which indicates that there is a special doi which overrides the normal DOI.

the doi will be created on the publish, so the 856 field will show up after publishing the record.

### Record view

![Record view](marc21_record_view.png)

A records view consists of two major parts:
- the page body,
- the sidebar.

#### The page body

The page body consists - from top to bottom - of:
- a header including publication date and COAR publication version information, the ressource type and its accessibility status,
- the publication title,
- a list of creators and contributors, including role, ORCID and affiliation if given,
- the publisher and ISBN,
- the publications abstract/content,
- and a list of files attached to the record and a file previewer.

#### The sidebar

The sidebar comprises:
- view and download statistics,
- the *DOI* badge and a copy button to copy the DOI to clipboard,
- an *Additional Bibliographic Data* section, which is by default collapsed and comprises - depending on the records metadata:
   - the license,
   - keywords,
   - an alternate title,
   - information on series and volume,
   - map coordinates and scale,
- an *Export* section.


## Tests


```console
uv run ./run-tests.sh
```
