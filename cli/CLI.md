# SBE CLI

Command line tool for Symphony Backend Ecosystem development workflows.

## Installation

Symlink the `sym` wrapper script to a directory on your PATH:

```bash
ln -s /path/to/SBE-localdev/cli/sym /usr/local/bin/sym
```

---

## Commands

### `sym git`

Git utilities for working with SBE repositories.

---

#### `sym git fetch`

Runs `git fetch -p` in the current directory, pruning any remote-tracking references that no longer exist on the remote.

Exits with an error if the current directory is not a git repository.

```bash
sym git fetch
```

---

#### `sym git remote add`

Adds an `upstream` remote to the current repository, derived from the existing `origin` URL with the owner replaced by the specified GitHub organisation. Does nothing if an `upstream` remote already exists.

```bash
sym git remote add [-remote OWNER]
```

**Options**

| Option | Default | Description |
|---|---|---|
| `-remote OWNER` | `SymphonyOSF` | GitHub organisation to use as the upstream owner. |

**Examples**

```bash
# Add upstream pointing to SymphonyOSF (default)
sym git remote add

# Add upstream pointing to a different organisation
sym git remote add -remote SymphonyBDT
```

**Behaviour**

- If `upstream` already exists, prints its current URL and exits cleanly.
- Derives the upstream URL from `origin` by replacing the owner segment, supporting both HTTPS (`https://github.com/<owner>/<repo>.git`) and SSH (`git@github.com:<owner>/<repo>.git`) formats.
- Exits with an error if the current directory is not a git repository or if no `origin` remote is found.
