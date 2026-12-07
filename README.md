# WhatIGit
A CLI that summarizes your Git activity for the week

<img width="1342" height="310" alt="image" src="https://github.com/user-attachments/assets/dc984a67-eb23-42c0-8794-df5814d0c3df" />

## Name note
While the project is called WhatIGit the commands use gitweek.

## Requirements
- Python 3.11
- Git

## Install
- If you have not installed uv or pipx install (Either works )
```bash
uv install
pipx install
```

- Installing
```bash
uv tool install git+https://github.com/darksunnp/WhatIGit
```

- Checking if installed
```bash
gitweek --help
```

- Try once without installing
```bash
uvx --from git+https://github.com/darksunnp/WhatIGit gitweek
```

- Updating
```bash
uv tool upgrade gitweek
```

- Removing
```bash
uv tool uninstall gitweek
```
## Usage
```bash
# The repo you are currently in and want the info
gitweek

#Another repo you want to know of
gitweek path/to/repo

# All options
gitweek --help
```

> [!WARNING]
> Run these commands inside a repo where you have made commits otherwise it will show an empty week.

## How it finds your commits
- It finds your commits using your author email which needs to march your global git email

- How to see your email
```bash
git config --global user.email
```

- How to set it (if you havent or needs to be changed)
```bash
git config --global user.email "you@example.com"
```

- Debugging
```bash
# How to know which emails your commits actually used
git log --format=%ae -5
#This prints the email of last 5 commits
```

## What counts as "this week"
- Today + 6 past days in your local time
- All Branches, No stashes
- No merge commmits
- Author date is tracked so no rebased old work is counted

## Development

## Roadmap

## License
[MIT](https://github.com/darksunnp/WhatIGit/blob/main/LICENSE) 