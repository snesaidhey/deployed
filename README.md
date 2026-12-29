<a href="deployed/example/draft.md"><picture>
<source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg">
<img src="docs/banner-dark.svg" alt="Deployed. A fact from a handover report, a support ticket and a customer call each move across into a case study, as what it runs on, what went wrong and what fixed it.">
</picture></a>

Deployed is a Claude skill that writes a technical case study from the records of a software deployment. Give it the handover report, support tickets and call notes, and it works out what was installed, what went wrong and how it was fixed.

It's for the case studies engineers read before they choose a product. The detail they want usually exists already, but it's spread across tickets and reports that nobody outside the team sees.

[![Two pages from a case study it wrote: scale figures, an architecture diagram, decisions with reasons, and problems with their causes and fixes.](docs/example.png)](deployed/example/draft.md)

**[Read this one in full](deployed/example/draft.md)**, or see [the records it was written from](deployed/example/sources). The customer, the product and the records are made up.

## What the case study covers

| Section | What it answers |
| --- | --- |
| Architecture | What's installed, and how does it connect? |
| Sizing | What hardware, and for how much load? |
| Decisions | Why was it set up this way and not another? |
| Rollout | What order was it done in? |
| Problems | What broke, why, and what fixed it? |
| Running it | Who looks after it, and how much work is it? |
| Results | What changed, and how was it measured? |
| Where it fits | When would this be the wrong setup? |

The sections come from research into what engineers ask about a deployment. If the records have nothing for one, it's left out and listed as a gap on a separate [reviewer sheet](deployed/example/reviewer-sheet.md).

## How it works

Claude does the reading and writing. Scripts do the checking.

| Step | What happens | Done by |
| --- | --- | --- |
| Sort | Labels each statement as technical, product, delivery, commercial or personal. Only technical and product ones can be used | Claude |
| Quote | Saves each fact with the whole sentence it came from | Claude |
| Check facts | Looks for every sentence in the records, word for word | `check_factsheet.py` |
| Write | Writes the case study from those facts | Claude |
| Check draft | Fails it for a number that isn't in the facts, a price, or a guess written as certain | `check_draft.py` |
| Read again | Puts each claim about a cause or an order next to the lines about it, and judges whether it holds | `evidence.py`, then Claude |

<picture>
<source media="(prefers-color-scheme: light)" srcset="docs/lines-light.svg">
<img src="docs/lines-dark.svg" alt="A stated fact goes in as it is. A guess goes in as a suspected cause. A request is left out, because no record says it happened.">
</picture>

## Why it's built this way

- **Scripts check the facts, not Claude.** A model checking its own writing tends to agree with itself. A script either finds the sentence in the record or it doesn't.
- **Quotes have to be whole sentences.** "The branch firewall closing idle connections" sounds like the cause. The full sentence starts with "The cause could be".
- **Asked for doesn't mean done.** Tickets are full of plans. A change only goes in if a record says it was made.
- **Gaps go in their own file.** Nobody can send out a case study that says "to be confirmed". The reviewer sheet lists what's missing and who would know.
- **Similar problems stay separate.** Giving two problems one cause makes a neater story, and it's an easy way to write something false.

## Use it

For Claude Code:

```
git clone https://github.com/snesaidhey/deployed
mkdir -p ~/.claude/skills
cp -r deployed/deployed ~/.claude/skills/
```

For the Claude app, download this repo, zip the `deployed` folder inside it and upload that under Customize > Skills.

Put the records in a folder as text files, and ask:

```
Write a technical case study from the records in this folder. Don't name the customer.
```

The scripts need Python 3 and nothing else, and they don't go online. `python3 demo.py` plants eight mistakes in the example and shows each one being caught.

## Limits

- If a record is wrong, the case study will be too.
- A real number in the wrong place gets through. "62 GB of memory" passes if there are 62 servers.
- So does an added claim with no number in it, like "which the auditor approved".
- Claude reads the records, so check you're allowed to share them with it.

Have someone who knows the deployment read it before it goes out.

---

[![By Sneha, with AI](docs/sign.svg)](https://github.com/snesaidhey)
