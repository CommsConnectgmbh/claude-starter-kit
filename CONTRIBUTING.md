# Contributing

Thanks for taking a look. This kit grows through additions drawn from real work.

**Found a bug?** Open an [issue](../../issues/new/choose) with the command, error message, and operating system.

**Have an idea or a skill to share?** Open an issue or submit a PR. Small, focused contributions are better than large, untested ones.

## Contribute a skill or agent

- A skill is a folder under `skills/<name>/` containing a `SKILL.md`. Use the existing skills as examples.
- An agent is a single `.md` file under `agents/` with frontmatter (`name`, `description`, `tools`).
- Use English by default, write plainly, and do not invent facts. Domain agents for law or tax must require sources and include a disclaimer.
- Show that it helps. Run the task without the skill first, then with it. Drop test cases that already pass without it, and make sure your check rejects a wrong answer. Say how many runs you made.
- Keep changes additive: only rework existing material when necessary.

## Suggest a skill for the packs

Open an issue with a link to the skill and one sentence on what it does better than what is there. The criteria are in [docs/15-skill-packs.md](docs/15-skill-packs.md#how-the-skills-were-chosen).

Maintainers: an entry in `catalog/catalog.json` pins a source commit. Raise it only after reading the full diff of every skill from that source. `python3 -c "import kit; print(kit.tree_hash('path/to/skill'), kit.count_files('path/to/skill'))"` prints hash and file count, and `python3 kit.py verify-catalog` downloads every source and compares all entries.

## Before opening a PR

- Run `bash -n install.sh` and check any changed `.sh` files for syntax errors.
- If you reference a new file in the README, make sure it exists.
- No secrets, real keys, or personal data. Use `.env` or placeholders.

The license is MIT. Your contributions use the same license.
