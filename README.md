# arbor
arbor draws any folder as a text tree you can paste into a README, a ticket or a chat, without needing the `tree` command on your machine.

```
myproject
|-- docs/
|   `-- guide.md
|-- src/
|   |-- main.py
|   `-- util.py
`-- README.md

2 directories, 4 files
```

## Usage

1. Run `python3 app.py`.
2. Press "Pick folder..." (or Ctrl+O) and choose a directory. The tree prints at once.
3. Adjust depth, ignore patterns or sizes, then press "Print tree" (or Ctrl+Enter) to redraw.
4. Copy the result, or save it as a plain text file or a Markdown file.

To run without cloning the project, download `arbor.pyz` from the Releases page and start it with `python3 arbor.pyz`. Python 3.8+ with Tk is needed; Debian and Ubuntu users can install it via `sudo apt install python3-tk`.

## Options

| Control | Effect |
| --- | --- |
| Depth | How many levels to descend. Zero means no limit. The default is 3. |
| Ignore | Comma-separated names or wildcards to skip, such as `.git, node_modules, *.pyc`. |
| Sizes | Adds `[1.5 KB]` after each entry. A folder shows the total of everything inside it. |
| Box lines | Draws with Unicode line characters instead of plain ASCII. |

Ignore patterns are matched with `fnmatch` against each entry's own name, not its path, so `build` hides every folder called build at any depth. Matching is case sensitive on Linux and macOS filesystems that are, and follows the operating system's rules on Windows. A skipped folder is skipped entirely, including from size totals.

## Output details

- Folders come first in every listing, then files, each group sorted without regard to case.
- Folders carry a trailing slash.
- Symbolic links are listed with an arrow and the target, and are never followed, which prevents endless loops.
- A summary line counts what is visible: directories and files that passed the ignore list and fit the depth limit.
- Folders deeper than the limit are still listed, but their contents are not, and their size, if shown, still includes everything beneath.
- Unreadable folders are shown without contents, rather than raising an error.

## Recipes

**Document a project layout.** Set depth to 2, ignore `.git, node_modules, __pycache__, dist, *.egg-info`, print, and save as Markdown. Paste the block into your contributing guide, then trim it by hand to explain only the folders that matter.

**Compare two checkouts.** Save each as text and run your favourite diff tool over the two files. Because ordering is deterministic, identical layouts give identical files, and any difference points straight at a moved or missing entry.

**Audit a backup.** Turn on sizes with depth 1. A folder that is far smaller than its sibling usually means something did not copy.

**Share a skeleton.** To show a layout without leaking file names, you will need to edit the output yourself; arbor has no redaction option.

## What the symbols mean

In ASCII mode a pipe joins siblings that still have more entries below them, a backtick and two dashes mark the final entry in a folder, and a pipe with two dashes marks all the others. Box mode draws the same shapes with Unicode corners and tees. Either way, indentation is four columns per level, so the tree stays readable in any monospace font and survives being quoted in an email.

## Why it skips nothing silently

Every entry that passes the ignore list is printed or counted, and the final line always tells you how many directories and files you are looking at. If that number surprises you, the ignore field is the first place to look, since a pattern like `*.py` hides more than you might remember.

## Saving

"Save as text..." writes exactly what you see. "Save as Markdown..." wraps it in a fenced code block so it renders in monospace on forges and wikis. Both use UTF-8, which matters if you switch on box lines.

## Settings

The last folder, depth, ignore list and the Sizes choice are stored in `settings.json` under `~/.config/arbor/`, or `%APPDATA%\arbor` on Windows. They load at the next start, but the tree is not drawn until you ask for it, so a slow network drive never delays the window.

## Constraints

- Output stops after 20,000 lines to keep the window responsive, and says so on the last line.
- Large folders with sizes turned on take longer, since each folder total needs a walk of its contents.
- The text area is not a live view. If files change you have to print again.
- There is no gitignore parsing. Name patterns are the only mechanism.
- Box lines need a font with the drawing characters, which nearly all monospace fonts have but a few old ones do not.
- Windows junctions and macOS aliases are treated as ordinary entries.

## Tips

Use depth 1 to get a quick overview of an unfamiliar project, then raise it where something looks interesting. When pasting into issue trackers that mangle spacing, use the Markdown save, or paste inside a code fence of your own.

Turn on sizes to find out why a folder is heavy. The biggest entries are not sorted to the top, but the numbers make the culprit easy to spot.

## Not yet done

- Sort by size.
- Honour `.gitignore` files.
- Filter to a file extension.
- A collapsible tree view rather than text.

## License

MIT.
