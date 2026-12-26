# Feedback to Principles

[한국어](README.md)

**Stop giving the same feedback again: group similar comments into one question and check the whole product with it.**

![Two similar comments grouped into one question](docs/overview.svg)

## When to use it

- You are giving your agent the same kind of feedback for the third time.
- The screen you fixed is better, but the others are not.
- You want to turn scattered comments into a standard for the team.

## Get started

1. In a terminal on a computer with Claude Code, run two lines.

<pre>claude plugin marketplace add dennis7676/feedback-to-principles
claude plugin install feedback-to-principles@feedback-to-principles-catalog</pre>

2. Open a new session, type `/feedback-to-principles:feedback-to-principles` and say: **"Collect my feedback so far and turn it into principles"**
3. You get 3 to 7 principles per project. Each one has a question you can answer with yes or no by looking at a screen. Then you check the whole product with those questions.

You and your agent find the principles. The tool keeps one ledger file per project and judges fixed rules only.

## Try it in 30 seconds

You can look before you install. Download the repository and, from its root, run the synthetic example. It judges one made-up project that ships with the repository and reads nothing else on your computer.

```sh
tool=plugins/feedback-to-principles/scripts/main.py
python3 "$tool" example
```

```text
Project "recipe-box" | as of 2026-03-20
ID | Principle | Cases | Last review | Verdict
P1 | Every change can be taken back | 2 | 2026-03-06 | ok
P2 | An error names the next step | 2 | 2026-03-10 | FIX: the question does not end with a question mark
P3 | Work in progress is visible | 1 | 2026-03-11 | FIX: only 1 case, put it back on hold
Cases without a principle
C6, C7 | steady-layout | FIX: 2 cases share this, write one principle
C8 | calm-color | keep on hold, 1 case is not a principle
Active 3 of 7 | To fix 3
```

P1 has two cases, a question and a recorded review. The question for P2 is a feeling, not a question. P3 has one case, so it is not a principle yet. C6 and C7 came from different screens but share one property, so it is time to write one principle for both.

## Why not turn each comment into a rule

A single piece of feedback is a case. If you fix cases one by one, the same kind of defect stays on the other screens. If you write one rule per comment, the rules pile up and nobody checks them all. So this project follows these rules.

| Rule | Reason | Who checks |
|---|---|---|
| Only a property shared by 2 or more cases becomes a principle. A single case stays on hold. | One comment may be about that one screen. | The tool |
| Every principle has a question you can answer yes or no while looking at a screen. | "Is it intuitive?" cannot be checked. | The tool sees the question mark, a person judges the wording |
| When a principle is new or gains a case, check the whole product. | Fixing only the reported spot makes the principle pointless. | The tool compares dates, the agent does the check |
| Keep 3 to 7 principles per project. Above that, merge the closest ones. | Principles nobody can remember are not used. | The tool checks the upper limit |
| A principle shared across projects needs cases from 2 or more projects and a person's confirmation. | It keeps out philosophy without evidence. | The tool and a person |
| A principle unused for 90 days is archived, not deleted. | A new case brings it back. | The tool |

A question is feedback too. "Is it still saving?" means that progress is not visible.

The author used this procedure on 9 projects from July to October 2026 and wrote 9 principle documents. In the first use, 11 pieces of feedback became 6 principles, and the whole product was checked in the same session. Three things went wrong along the way.

- With an abstract question, the check cannot start.
- When the check is postponed, the document exists and the product stays the same.
- When held cases are not written down, nobody notices the second one.

## Install

The quickest way is the two lines in [Get started](#get-started). Below is how to use a downloaded copy.

Clone or unzip the project on macOS or Linux. Use Python 3.9 or newer. No additional packages are required. Other coding agents can run the same commands.

For Claude Code, run these commands from the project root. In a new session, enter `/feedback-to-principles:feedback-to-principles` and ask it to turn your feedback so far into principles. Disable it from the plugins menu at any time.

```sh
claude plugin marketplace add .
claude plugin install feedback-to-principles@feedback-to-principles-catalog
```

## Set up your folder

1. Create a folder for your ledgers and choose it. The folder must exist.

```sh
mkdir -p "$HOME/principle-ledgers"
python3 "$tool" setup --directory "$HOME/principle-ledgers"
python3 "$tool" config
```

2. The first setup creates `~/.config/feedback-to-principles/config.json`. If set, XDG_CONFIG_HOME replaces the configuration base. See the [sample](config.example.json).
3. Create a ledger named after your project. An existing ledger is never replaced.

```sh
python3 "$tool" new --project my-app
```

4. Add feedback one case at a time. Use said for the words, need for what the person could not do, and property for a short label that groups it with other cases. You do not choose between hold and principle. The tool looks for a matching case and tells you what comes next.

```sh
python3 "$tool" add --project my-app --said "The import failed. What now?" --need "Know what to do after a failure" --property next-step
```

5. When two cases share a property, write the principle into the principles list of the ledger file. Cases with the same property are its evidence.

```json
{
  "id": "P1",
  "property": "next-step",
  "text": "An error names the next step",
  "question": "Does this error tell me what to do next?",
  "status": "active",
  "last_review": "2026-03-10"
}
```

6. Check the whole product with the question, enter that date as last_review, then judge the ledger. The exit code is 1 while something is left to fix.

```sh
python3 "$tool" check --project my-app
python3 "$tool" list
```

The list command shows every project and the properties seen in 2 or more of them. To share one, create a shared ledger with `new --project shared` and write the principle there. It passes only after a person confirms it and you enter that date as confirmed. In the original project, change the status of the principle to shared.

Set the status of an unused principle to archived. The tool changes an existing ledger only when you add a case. To remove a ledger, delete its file yourself.

## Settings

The folder is chosen from the `--directory` argument, the `FEEDBACK_TO_PRINCIPLES_DIRECTORY` environment variable, your configuration, then the default. The first setup saves the folder. Edit the configuration file to change it later.

| Key | Default | Use |
|---|---|---|
| version | 1 | Identifies the configuration format. |
| directory | principle-ledgers under your home folder | Where ledgers are stored. |
| max_principles | 7 | The most active principles one ledger can hold. |
| archive_after_days | 90 | A principle unused for longer than this is marked for the archive. |

The minimum of 2 cases is not a setting. Lowering it to 1 would bring back one rule per comment.

## Update

With Git, run `git pull --ff-only`. With a ZIP, unpack the new release into a new folder. For the plugin, refresh the marketplace and update. Your configuration and ledgers stay outside the project. New keys are filled from defaults at run time. Existing files are not rewritten.

## Questions

**Does the tool write the principles?** No. The agent proposes the shared property and the wording, and you confirm them. The tool checks case counts, question marks, the limit and dates. It cannot tell whether a question is a good one.

**Do I ignore feedback that came up once?** No. Fix it now if it needs fixing. Only the principle waits. Keep the case in the ledger so that you notice the second one.

**Is it good when existing principles explain all feedback?** Be suspicious. You may be forcing a new kind of complaint under an old label. If a principle does not explain it, give it a new property.

**What if a shared principle and a project principle conflict?** Follow the project principle, because it is more specific, and write down why. The tool does not check this.

## Troubleshooting

- "Name the property" means the label is empty or contains spaces.
- "two principles for one property" means you need to merge them.
- When you merge close principles, also change the property of their cases to the label you keep. Otherwise those cases go back on hold.
- "No folder is set yet" means setup has not run. Follow "Set up your folder" first.
- "Folder not found" means the folder does not exist. Create it or choose another one.
- For another path error, check that the ledger exists. In a new terminal, set the tool variable from the example again.

## Related work

[claude-reflect](https://github.com/BayramAnnakov/claude-reflect) captures the corrections you give Claude Code and, after you review them, saves them to CLAUDE.md and skill files. It can also merge similar entries. Choose it when you want the agent to remember a correction in the next session. This project captures nothing automatically. It deals with properties of the product more than the behavior of the agent, and it waits for two cases instead of saving one correction as a rule. The result is a set of questions for checking the whole product, not a set of instructions. You can use both.

See [contributing](CONTRIBUTING.md) and [security](SECURITY.md). Released under the [MIT](LICENSE) license.
