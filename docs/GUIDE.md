# Scriptoon guide

[بالعربي](GUIDE.ar.md)

Plain text is enough: Scriptoon splits it into scenes and picks the drawings. Use the marks below when you want more control.

## Writing the script

| Write | You get |
|---|---|
| `# Title` | A new part with a title |
| `- Point` or `1. Step` | A list |
| A line in Arabic | A side note, not spoken |
| Code between ` ``` ` and ` ``` ` | Code written on screen, not spoken |
| `\| a \| b \|` rows | A table, not spoken |
| `A -> B -> C` | Steps joined by arrows |
| `Q (Final Spring 2024): ...`, then `A) ...` lines and `Answer: A` | A question, a pause, then the answer |

## Slides

Press **Add a slide**, click one, and change its words. A slide starts with ` ``` ` and its type, and ends with ` ``` `. It is drawn step by step with the voice. A line that starts with `>` is what the voice says about the lines above it.

````
```steps Solve the equation
2x + 3 = 11
2x = 8 # subtract 3 from both sides
> Take 3 away from both sides, so 2x equals 8.
x = 4 # divide by 2
> Divide by 2, and x equals 4.
```
````

| Type | Draws | How to write it |
|---|---|---|
| `flow` | Steps with arrows | `A -> B -> C` |
| `cycle` | A loop | `A -> B -> C` |
| `sequence` | Messages between two sides | `Client -> Server: SYN`, and `== Phase` |
| `compare` | A comparison | `TCP vs UDP`, then `Speed: slow \| fast` |
| `steps` | A worked problem | One line per step, with the reason after ` # ` |
| `graph` | A graph | `y = x^2 - 4`, `(2, 0) Root`, `x: -5 to 5` |
| `gantt` | A CPU schedule | `P1 0-5` |
| `venn` | Sets | `A: Football`, `A only: 12`, `both` |
| `tree` | A tree | Spaces at the start of a line set its level |
| `timeline` | Dates | `1991: First website` |
| `mistake` | Wrong and right | `Wrong: ...`, `Right: ...` |
| `terminal` | Commands | `$ ls -l`, with the output below |
| Any language, such as `python` | Code, line by line | Add `> explanation` under the lines |

Full scripts to copy: [example.txt](../examples/example.txt) and [slides.txt](../examples/slides.txt).

## If something goes wrong

- **It stopped halfway.** Press **Make video** again with the same choices. It continues from where it stopped.
- **It is slow.** Drawing uses about half of the processor so the computer stays usable. Short scripts finish sooner.
- **"The script must be in English".** The voice cannot speak Arabic.
