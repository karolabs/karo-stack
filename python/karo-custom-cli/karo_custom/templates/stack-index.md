---
# SPDX-FileCopyrightText: © ${year} ${author}
#
# SPDX-License-Identifier: ${license}

icon: lucide/container
weight: 0
---

# ${stack}

> DESCRIPTION_HERE

<!-- Defaults -->

``` yaml { title="Ansible vault" }
# ${stack}

${group}_${stack}_enabled: false

${group}_${stack}_stack:
--8<-- "{{ page.url}}/stack.yml:docs"
```

<!-- Containers -->

??? abstract "${stack}"

    <div class="grid cards" markdown>

    - :simple-github: [Repository](REPO_URL_HERE)
    - :lucide-bookmark: [Documentation](DOCS_URL_HERE)

    </div>
