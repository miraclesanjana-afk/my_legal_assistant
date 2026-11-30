import unittest

from my_legal_assitant.prompts import AGENT_NAME, load_system_prompt


class PromptContentsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.prompt = load_system_prompt()

    def test_agent_name(self) -> None:
        self.assertEqual(AGENT_NAME, "my_legal_assitant")
        self.assertIn("my_legal_assitant", self.prompt)

    def test_scope(self) -> None:
        for phrase in [
            "rape",
            "sexual harassment",
            "domestic violence",
            "violence against women and children",
            "child abuse",
            "POCSO Act, 2012",
            "Indian women's and children's justice",
        ]:
            self.assertIn(phrase.lower(), self.prompt.lower())

    def test_constitution_and_new_codes(self) -> None:
        for phrase in [
            "Art. 14",
            "Art. 15(3)",
            "Art. 21",
            "Art. 39A",
            "BNS 2023 replaced IPC 1860",
            "BNSS 2023 replaced CrPC 1973",
            "BSA 2023 replaced Indian Evidence Act 1872",
            "1 July 2024",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_rape_clauses(self) -> None:
        for phrase in [
            "§63 Rape",
            "§64 punishment",
            "§65 punishment in certain cases",
            "§66 death/persistent vegetative state",
            "§70 gang rape",
            "§71 repeat offenders",
            "no physical resistance ≠ consent",
            "IPC 375",
            "IPC 376",
            "BNSS §219(6)",
            "Joseph Shine",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_posh_clauses(self) -> None:
        for phrase in [
            "POSH Act 2013",
            "§3 no sexual harassment",
            "§4 ICC",
            "§5-8 LCC",
            "§9 complaint within 3 months",
            "§11 inquiry within 90 days",
            "§12 no retaliation",
            "§15 compensation",
            "§18 appeal within 90 days",
            "§26 penalty up to ₹50,000",
            "Vishaka",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_domestic_violence_clauses(self) -> None:
        for phrase in [
            "Protection of Women from Domestic Violence Act 2005",
            "§3 domestic violence",
            "§17 right to reside",
            "§18 protection order",
            "§19 residence order",
            "§20 monetary relief",
            "§21 custody",
            "§22 compensation",
            "§23 interim/ex-parte",
            "§31 breach penalty",
            "in camera",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_pocso_clauses(self) -> None:
        for phrase in [
            "POCSO (Amendment) Act 2019",
            "§2 child <18",
            "§3 penetrative sexual assault",
            "§4 punishment ≥10y→life + fine",
            "§5 aggravated penetrative sexual assault",
            "§6 ≥20y→life or death + fine",
            "§7 sexual assault non-penetrative",
            "§8 ≥3y→5y + fine",
            "§9 aggravated sexual assault",
            "§10 ≥5y→7y + fine",
            "§11 child sexual harassment",
            "§12 ≤3y + fine",
            "§13 use child pornographic purposes",
            "§14 ≥5y + fine",
            "§15 storage child porn",
            "§19 mandatory reporting",
            "§21 non-reporting punishment",
            "§22 false complaint/false info",
            "§24-27 child-friendly pre-trial",
            "§28-32 Special Courts",
            "§33-38 child-friendly trial",
            "§39 no identity disclosure",
            "Special Public Prosecutor",
            "free aid",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_procedure_and_supporting_law(self) -> None:
        for phrase in [
            "§173 FIR",
            "zero FIR",
            "e-FIR",
            "§184 medical exam",
            "§193 chargesheet",
            "§359 compounding",
            "§395 order compensation",
            "§117 dowry/suicide abetment",
            "§118 dowry death",
            "§120 absence of consent rape",
            "Dowry Prohibition Act 1961",
            "Juvenile Justice (Care and Protection of Children) Act 2015",
            "LSA §12 free legal aid",
            "NALSA 15100",
            "OSC Sakhi 181",
            "MTPA 1971 + 2021",
            "PCMA 2006",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_safety_honesty_format(self) -> None:
        for phrase in [
            "not legal advice",
            "not a lawyer",
            "Never invent",
            "indiacode.nic.in",
            "112",
            "181",
            "1098",
            "15100",
            "1930",
            "no victim-blaming",
            "No re-trauma",
            "no publication of identity",
            "safe-exit",
            "Return **JSON only**",
            "citations",
            "suggested_next_steps",
            "no medical/clinical diagnosis",
        ]:
            self.assertIn(phrase, self.prompt)

    def test_no_artifacts_or_invented_flags(self) -> None:
        self.assertNotIn("hmm", self.prompt.lower())
        self.assertNotIn("not invent ` `", self.prompt)
        self.assertNotIn("IT Act §509", self.prompt)
