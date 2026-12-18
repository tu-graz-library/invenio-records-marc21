/*
 * SPDX-FileCopyrightText: 2026 Graz University of Technology.
 * SPDX-License-Identifier: MIT
 */

import React, { Component } from 'react'
import { Tab } from 'semantic-ui-react'

export class RecordContentTabs extends Component {

    render() {
        const { contents = [] } = this.props;

        const panes = contents.map((textContent, index) => ({
            menuItem: `Content ${index + 1}`,
            pane: {
                key: `tab-${index}`,
                content: textContent,
            }
        }));

        return <Tab panes={panes} renderActiveOnly={false} />;
    }
}
