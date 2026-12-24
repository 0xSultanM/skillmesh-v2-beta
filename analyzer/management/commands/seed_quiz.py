"""Seed the skill-verification question bank.

Starter set: 5 skills x 8 questions, version 1. Questions and answers were
authored carefully but still need an owner review before the pilot (the
plan's rule: generate, then a human checks). Re-running is idempotent per
skill+version, so corrections ship as version 2 rather than silent edits.
"""
from django.core.management.base import BaseCommand

from analyzer.models import QuizQuestion
from taxonomy.models import Skill

VERSION = 1

# (prompt, choices, correct_index, explanation)
BANK: dict[str, list[tuple]] = {
    "python": [
        ("Which of these types is immutable?",
         ["list", "dict", "set", "tuple"], 3, "Tuples cannot be changed after creation."),
        ("What does len([1, 2, 3]) return?",
         ["2", "3", "4", "An error"], 1, "The list has three items."),
        ("Which keyword turns a function into a generator?",
         ["async", "yield", "await", "lambda"], 1, "yield produces values lazily."),
        ("Accessing a missing dict key with d[\"x\"] raises:",
         ["IndexError", "KeyError", "ValueError", "TypeError"], 1, "Use d.get(\"x\") for a default."),
        ("What is the result of \"a,b\".split(\",\")?",
         ["['a', 'b']", "'a b'", "('a', 'b')", "['a,b']"], 0, "split returns a list of parts."),
        ("Why is a mutable default argument (def f(x=[])) risky?",
         ["It is slower", "The list is shared between calls", "It is copied each call", "It cannot be changed"],
         1, "Defaults are created once, not per call."),
        ("What does list(range(3)) produce?",
         ["[1, 2, 3]", "[0, 1, 2]", "[0, 1, 2, 3]", "[3]"], 1, "range stops before the end value."),
        ("The `is` operator compares:",
         ["values", "types", "identity", "sizes"], 2, "Use == to compare values."),
    ],
    "sql": [
        ("Which clause filters grouped results?",
         ["WHERE", "HAVING", "GROUP BY", "ORDER BY"], 1, "HAVING applies after aggregation."),
        ("Which join keeps all rows from the left table?",
         ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "CROSS JOIN"], 1, "LEFT JOIN keeps unmatched left rows."),
        ("How do you count all rows in a table t?",
         ["SELECT COUNT(*) FROM t", "SELECT SUM(*) FROM t", "COUNT t", "SELECT ROWS(t)"], 0,
         "COUNT(*) counts rows."),
        ("A primary key must be:",
         ["unique and not null", "indexed but nullable", "always numeric", "auto-incremented"], 0,
         "Primary keys identify a row uniquely."),
        ("Which keyword removes duplicate rows from a result?",
         ["UNIQUE", "DISTINCT", "GROUP", "FILTER"], 1, "SELECT DISTINCT removes duplicates."),
        ("Sort results by column name:",
         ["SORT BY name", "ORDER BY name", "GROUP BY name", "RANK BY name"], 1, "ORDER BY sorta."),
        ("AVG() computes:",
         ["the median", "the average of non-null values", "the sum", "the most common value"], 1,
         "AVG ignores NULLs."),
        ("An index mainly helps to:",
         ["reduce storage", "speed up lookups", "enforce types", "encrypt data"], 1,
         "Indexes trade write cost for read speed."),
    ],
    "docker": [
        ("Which instruction sets the base image?",
         ["FROM", "BASE", "IMAGE", "RUN"], 0, "FROM must come first."),
        ("Which instruction adds files from the build context?",
         ["ADD ALL", "COPY", "PUT", "MOUNT"], 1, "COPY copies files into the image."),
        ("Which command builds an image from a Dockerfile?",
         ["docker run", "docker build", "docker pull", "docker create"], 1, "docker build -t name ."),
        ("EXPOSE mainly:",
         ["publishes the port on the host", "documents the intended port", "opens firewall rules", "routes traffic"],
         1, "Publish with -p at run time."),
        ("A volume is used to:",
         ["speed up builds", "persist data outside the container filesystem", "isolate networks", "store secrets"],
         1, "Volumes survive container replacement."),
        ("Best practice for layer caching:",
         ["copy source before manifests", "copy dependency manifests before source", "run everything in one RUN",
          "disable caching"], 1, "Manifests change less often than source."),
        ("ENTRYPOINT defines:",
         ["the image name", "the main executable", "the working directory", "the user"], 1,
         "ENTRYPOINT is the command run on start."),
        ("docker ps lists:",
         ["all images", "running containers", "stopped containers only", "volumes"], 1,
         "Use docker ps -a for all containers."),
    ],
    "javascript": [
        ("`===` compares:",
         ["values only", "with type coercion", "values and types", "references only"], 2,
         "Strict equality has no coercion."),
        ("Reassigning a `const` binding:",
         ["is allowed", "throws an error", "creates a copy", "silently fails"], 1,
         "const prevents rebinding (not mutation of objects)."),
        ("An async function returns:",
         ["a promise", "undefined", "a callback", "a generator"], 0, "Always a Promise."),
        ("Which array method returns a new array of the same length?",
         ["filter", "map", "reduce", "find"], 1, "map transforms each element."),
        ("typeof null returns:",
         ["\"null\"", "\"object\"", "\"undefined\"", "\"boolean\""], 1, "A long-standing quirk."),
        ("`let` is scoped to:",
         ["the function", "the block", "the file", "the module"], 1, "let is block-scoped."),
        ("A resolved promise is in which state?",
         ["pending", "fulfilled", "rejected", "settled"], 1, "resolved === fulfilled."),
        ("To stop an event bubbling:",
         ["event.preventDefault()", "event.stopPropagation()", "event.stop()", "event.remove()"], 1,
         "stopPropagation halts bubbling."),
    ],
    "git": [
        ("Create and switch to a new branch:",
         ["git branch new", "git switch -c new", "git checkout new", "git new"], 1,
         "switch -c creates then switches."),
        ("Stage all changes:",
         ["git add -A", "git stage .only", "git commit -a", "git push all"], 0, "git add -A stages everything."),
        ("Undo the last commit but keep changes staged:",
         ["git reset --hard HEAD~1", "git reset --soft HEAD~1", "git revert HEAD", "git squash HEAD"], 1,
         "--soft keeps the changes staged."),
        ("Show commit history:",
         ["git status", "git log", "git diff", "git show-branch --all"], 1, "git log lists commits."),
        ("Download remote refs without merging:",
         ["git pull", "git fetch", "git merge origin", "git remote update --prune-only"], 1,
         "fetch updates refs without merging."),
        ("Rebase differs from merge by:",
         ["creating a merge commit", "rewriting history onto another base", "deleting commits", "changing the remote"],
         1, "Rebase replays commits on a new base."),
        (".gitignore excludes:",
         ["tracked files", "untracked files from being added", "committed history", "remote branches"], 1,
         "Ignored files are not added."),
        ("After resolving a merge conflict you:",
         ["commit immediately without staging", "stage the file then commit", "push and pull again", "delete the file"],
         1, "Resolved files must be staged."),
    ],
}


class Command(BaseCommand):
    help = "Seed the verification question bank (version 1)."

    def add_arguments(self, parser):
        parser.add_argument("--bank-version", type=int, default=VERSION)

    def handle(self, *args, **options):
        version = options["bank_version"]
        created = 0
        for slug, rows in BANK.items():
            skill = Skill.objects.filter(slug=slug).first()
            if not skill:
                self.stdout.write(f"skip {slug}: skill not in taxonomy")
                continue
            if QuizQuestion.objects.filter(skill=skill, version=version).exists():
                continue
            QuizQuestion.objects.bulk_create([
                QuizQuestion(skill=skill, version=version, prompt=p, choices=c,
                             correct_index=i, explanation=e)
                for p, c, i, e in rows
            ])
            created += len(rows)
        self.stdout.write(f"Quiz questions created: {created} (version {version})")
