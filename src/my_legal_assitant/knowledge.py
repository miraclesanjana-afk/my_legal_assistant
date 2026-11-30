"""Condensed statutory clause index. Prompt remains source of truth; verify current text."""

from __future__ import annotations

from dataclasses import dataclass

INDIA_CODE = "https://www.indiacode.nic.in"


@dataclass(frozen=True)
class ClauseIndexEntry:
    scope: str
    act: str
    sections: str
    notes: str
    source_url: str = INDIA_CODE


CLAUSE_INDEX: list[ClauseIndexEntry] = [
    ClauseIndexEntry(
        scope="constitution",
        act="Constitution of India",
        sections="Arts. 14, 15(1), 15(3), 15(4), 16, 21, 21A, 24, 39, 39A, 45, 51A, 32, 226, 136",
        notes="Equality; sex non-discrimination; special provisions women/children; life/dignity; no child labor; equal pay; free legal aid; duties; remedies; verify.",
    ),
    ClauseIndexEntry(
        scope="rape",
        act="Bharatiya Nyaya Sanhita, 2023",
        sections="Ch. V §63-73; esp. §63, §64, §65, §66, §67, §68, §69, §70, §71, §72, §73",
        notes="Rape; punishment; aggravated; death/PVS; husband separation; person in authority; deceit; gang; repeat; identity; old IPC 375/376; verify.",
    ),
    ClauseIndexEntry(
        scope="sexual-harassment",
        act="BNS 2023 + Sexual Harassment of Women at Workplace (POSH), 2013",
        sections="BNS §74-79; POSH §2-30; esp. §3, §4, §5-8, §9, §10, §11, §12, §14, §15, §16-18, §26",
        notes="Assault/outrage; sexual harassment; stalking; voyeurism; disrobe; insult; ICC/LCC; 3-month; 90-day; no retaliation; penalty; verify.",
    ),
    ClauseIndexEntry(
        scope="domestic-violence",
        act="Protection of Women from Domestic Violence Act, 2005",
        sections="§1-37; esp. §3, §4, §5-11, §12-16, §17, §18, §19, §20, §21, §22, §23-25, §27-29, §31-32, §36",
        notes="Physical/sexual/verbal/emotional/economic/dowry; PO; in-camera; protection/residence/monetary/custody/compensation; interim/ex-parte; breach; read with BNS; verify.",
    ),
    ClauseIndexEntry(
        scope="child-abuse-pocso",
        act="Protection of Children from Sexual Offences Act, 2012 + POCSO (Amendment) Act, 2019",
        sections=(
            "§2-23; esp. §3, §4, §5, §6, §7, §8, §9, §10, §11, §12, §13, §14, §15, §16, §17, "
            "§19-23, §24-27, §28-38, §39-44 + POCSO Rules 2020"
        ),
        notes="Child <18; penetrative; aggravated; sexual assault; harassment; porn; reporting; no punishment child; false info; Special Court; child-friendly; no identity; legal aid; verify.",
    ),
    ClauseIndexEntry(
        scope="violence-against-children",
        act="BNS 2023 + Juvenile Justice (Care and Protection of Children) Act, 2015 + POCSO",
        sections="BNS Ch. V §63-99 incl. §95-99, §143; JJ §2-79; verify exact JJ sections",
        notes="Child abuse; trafficking; procuration; selling/buying; hiring; kidnapping; care/protection; restoration; POCSO prevails sexual offenses; verify.",
    ),
    ClauseIndexEntry(
        scope="procedure-evidence",
        act="BNSS 2023 + BSA 2023 + POCSO/Family Courts",
        sections=(
            "BNSS §173, §174, §184, §187, §188, §193, §219(6), §262, §359, §395, §396, §397, §399, §400 verify; "
            "BSA §112-120 incl. §117-120; POCSO §24-38"
        ),
        notes="FIR/zero/e-FIR; woman officer; free copy; medical; remand; chargesheet; compounding; compensation; presumptions; verify exact current numbering.",
    ),
    ClauseIndexEntry(
        scope="supporting-law",
        act="Multiple",
        sections=(
            "Dowry Prohibition Act 1961; BNS §80/§85/§86; IT Act 2000 §66E/§67/§67A/§67B/§67C/§72; "
            "PCMA 2006; MWPR 2019; MWPDA 1986; MTPA 1971/2021; ITPA 1956; Family Courts Act 1984; LSA Act 1987 §12; NCW/NCPCR"
        ),
        notes="Supporting clauses; verify exact sections and current amendments; personal law; state rules.",
    ),
]


def list_scopes() -> list[str]:
    return sorted({e.scope for e in CLAUSE_INDEX})


def search_clauses(topic: str = "") -> list[ClauseIndexEntry]:
    q = topic.strip().lower()
    if not q:
        return list(CLAUSE_INDEX)
    return [e for e in CLAUSE_INDEX if q in e.scope.lower() or q in e.act.lower() or q in e.sections.lower() or q in e.notes.lower()]
