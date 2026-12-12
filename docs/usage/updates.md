---
# SPDX-FileCopyrightText: © 2026 hazzuk
#
# SPDX-License-Identifier: AGPL-3.0-only

icon: lucide/unlink
---

# Breaking updates

This page details any actions required to smoothly upgrade to new
karo-stack versions which contain breaking changes.

---

## v4.0.0

### Rename karo-custom repos directory

The expected name for the directory containing cloned
karo-custom repos has changed. You need to rename it
from `custom` to `repos`.

``` sh
mv /srv/karo/custom/ /srv/karo/repos/
```

### Update karo-custom repos

The expected structure of karo-custom repos has changed.
You must [update your custom repos](maintenance.md#repository-upgrades).

### Add new variables

New variables have been added which you can find inside the
[vault file example](../setup/configure/vault.md#create-your-vault).

Of the new variables, it's recommended you define `karo_compose_oidc_admin_email`.

## v3.0.0

### Remove your fork

To help simplify the setup process, forking the `karo-stack` repo is no longer the suggested setup method.
Unless you have a specific need to maintain a fork, it is strongly recommended to switch to the public repo instead.

1.  Switch to the public repo
    ``` sh
    cd /srv/karo
    git remote remove origin
    git remote add origin git@github.com:karolabs/karo-stack.git
    ```

2.  Delete your karo-stack fork on github
    - Go to `github.com/<username>/karo-stack/settings#danger-zone`
    - Select 'Delete this repository'

### Use the karo-custom repo

Stacks have been moved to a new repository.
This is to allow for anyone to create their own custom stacks.
Because of this, you'll need to setup the official `karo-custom` repo.

1.  Down your stacks
    ``` sh
    just compose down homeserver
    ```

2.  [Upgrade the karo-stack](maintenance.md#repository-upgrades)

3.  [Add the official karo-custom repo](https://custom.karolabs.dev/)

    !!! warning

        Make sure to check the [release notes](https://github.com/karolabs/karo-custom/releases)
        for the karolabs/karo-custom repo.

        - karolabs/karo-custom v1 is compatible with the original stacks (variable name changes only).

        - karolabs/karo-custom v2 and onwards has major breaking changes!

4.  Manually modify existing stack variables to match the new naming scheme
    ``` sh
    just vault homeserver
    ```

    !!! info

        Best way to do this is to simply copy the new Ansible vault examples for each stack.
        Then move your previous values across (be mindful to use the correct indentation).

5.  Up your stacks
    ``` sh
    just compose up homeserver
    ```

6.  Remove legacy compose files
    ``` sh
    sudo rm -rf /srv/docker/{core,extra}
    ```
