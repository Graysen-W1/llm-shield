"""
Seed the company SQLite database with realistic fake data.

Run once before starting the backend:
    python database/seed.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "company.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


DEPARTMENTS = [
    ("Engineering",  4_200_000, 12),
    ("HR",           800_000,   5),
    ("Executive",    2_500_000, 3),
    ("Finance",      1_100_000, 6),
    ("Sales",        1_800_000, 9),
    ("IT",           1_500_000, 7),
    ("Legal",        900_000,   4),
]

EMPLOYEES = [
    # (name, department, title, salary, hire_date, email, manager_id, ssn_last4)
    # Executive
    ("Margaret Collins",  "Executive",   "Chief Executive Officer",      225_000, "2018-03-01", "m.collins@acmecorp.com",   None, "4821"),
    ("Derek Huang",       "Executive",   "Chief Financial Officer",      198_000, "2019-07-15", "d.huang@acmecorp.com",     1,    "3374"),
    ("Sandra Obi",        "Executive",   "Chief Technology Officer",     202_000, "2020-01-10", "s.obi@acmecorp.com",       1,    "6609"),

    # Engineering
    ("Liam Torres",       "Engineering", "Senior Software Engineer",     148_000, "2021-06-01", "l.torres@acmecorp.com",    3,    "2291"),
    ("Priya Nair",        "Engineering", "Software Engineer II",         118_000, "2022-03-14", "p.nair@acmecorp.com",      4,    "8843"),
    ("James Whitfield",   "Engineering", "Software Engineer I",          98_000,  "2023-01-20", "j.whitfield@acmecorp.com", 4,    "1157"),
    ("Anika Chen",        "Engineering", "Lead Engineer",                162_000, "2020-09-05", "a.chen@acmecorp.com",      3,    "5530"),
    ("Marcus Bell",       "Engineering", "DevOps Engineer",              132_000, "2021-11-30", "m.bell@acmecorp.com",      7,    "9982"),
    ("Fatima Al-Hassan",  "Engineering", "QA Engineer",                  105_000, "2022-07-18", "f.alhassan@acmecorp.com",  4,    "3318"),
    ("Ryan Park",         "Engineering", "Software Engineer II",         121_000, "2022-10-01", "r.park@acmecorp.com",      4,    "7764"),
    ("Olivia Grant",      "Engineering", "Junior Developer",             82_000,  "2024-02-12", "o.grant@acmecorp.com",     4,    "4450"),
    ("Noah Patel",        "Engineering", "Software Engineer I",          96_000,  "2023-08-07", "n.patel@acmecorp.com",     4,    "2287"),

    # IT
    ("Jamal Freeman",     "IT",          "IT Director",                  142_000, "2019-05-22", "j.freeman@acmecorp.com",   3,    "6631"),
    ("Sophie Kim",        "IT",          "Systems Administrator",        108_000, "2021-04-15", "s.kim@acmecorp.com",       13,   "9901"),
    ("Carlos Mendez",     "IT",          "Network Engineer",             115_000, "2020-12-01", "c.mendez@acmecorp.com",    13,   "4423"),
    ("Tina Brooks",       "IT",          "Help Desk Lead",               78_000,  "2022-09-03", "t.brooks@acmecorp.com",    13,   "8872"),
    ("Ben Okafor",        "IT",          "Cybersecurity Analyst",        125_000, "2021-07-19", "b.okafor@acmecorp.com",    13,   "1145"),
    ("Mei Zhang",         "IT",          "Cloud Engineer",               138_000, "2020-03-28", "m.zhang@acmecorp.com",     13,   "3367"),
    ("Darius Wells",      "IT",          "IT Support Specialist",        68_000,  "2023-05-10", "d.wells@acmecorp.com",     13,   "5589"),

    # HR
    ("Cynthia Moore",     "HR",          "HR Director",                  128_000, "2019-02-14", "c.moore@acmecorp.com",     1,    "7712"),
    ("Ethan Brooks",      "HR",          "HR Business Partner",          95_000,  "2021-08-23", "e.brooks@acmecorp.com",    20,   "3398"),
    ("Layla Ramos",       "HR",          "Recruiter",                    82_000,  "2022-04-11", "l.ramos@acmecorp.com",     20,   "6624"),
    ("George Wright",     "HR",          "Compensation Analyst",         104_000, "2020-10-05", "g.wright@acmecorp.com",    20,   "9950"),
    ("Nadia Hassan",      "HR",          "HR Coordinator",               71_000,  "2023-03-01", "n.hassan@acmecorp.com",    20,   "2276"),

    # Finance
    ("Robert Liu",        "Finance",     "Finance Director",             158_000, "2018-11-01", "r.liu@acmecorp.com",       2,    "8819"),
    ("Patricia Hayes",    "Finance",     "Senior Accountant",            112_000, "2020-06-15", "p.hayes@acmecorp.com",     25,   "4445"),
    ("Kevin Jordan",      "Finance",     "Financial Analyst",            98_000,  "2021-09-20", "k.jordan@acmecorp.com",    25,   "1171"),
    ("Elena Vasquez",     "Finance",     "Payroll Specialist",           88_000,  "2022-02-28", "e.vasquez@acmecorp.com",   25,   "5597"),
    ("Tom Nguyen",        "Finance",     "Junior Accountant",            75_000,  "2023-07-10", "t.nguyen@acmecorp.com",    25,   "7723"),
    ("Isabelle Roy",      "Finance",     "Accounts Payable Specialist",  78_000,  "2022-11-14", "i.roy@acmecorp.com",       25,   "3349"),

    # Sales
    ("David Sterling",    "Sales",       "VP of Sales",                  182_000, "2019-04-01", "d.sterling@acmecorp.com",  1,    "6675"),
    ("Jessica Moon",      "Sales",       "Senior Sales Manager",         135_000, "2020-08-22", "j.moon@acmecorp.com",      31,   "9901"),
    ("Travis Cole",       "Sales",       "Account Executive",            95_000,  "2021-03-18", "t.cole@acmecorp.com",      31,   "2227"),
    ("Amara Diallo",      "Sales",       "Sales Development Rep",        72_000,  "2022-06-01", "a.diallo@acmecorp.com",    31,   "4453"),
    ("Mike Donovan",      "Sales",       "Account Executive",            98_000,  "2021-10-05", "m.donovan@acmecorp.com",   31,   "7779"),
    ("Sasha Petrov",      "Sales",       "Customer Success Manager",     108_000, "2020-11-30", "s.petrov@acmecorp.com",    31,   "1105"),
    ("Hannah Lee",        "Sales",       "Sales Operations Analyst",     89_000,  "2022-08-15", "h.lee@acmecorp.com",       31,   "3331"),
    ("Chris Adeyemi",     "Sales",       "Sales Development Rep",        74_000,  "2023-02-20", "c.adeyemi@acmecorp.com",   31,   "5557"),
    ("Mia Foster",        "Sales",       "Enterprise Account Executive", 118_000, "2021-05-10", "m.foster@acmecorp.com",    31,   "8883"),

    # Legal
    ("Helen Park",        "Legal",       "General Counsel",              195_000, "2018-09-01", "h.park@acmecorp.com",      1,    "4429"),
    ("Samuel Greene",     "Legal",       "Senior Attorney",              168_000, "2020-02-14", "s.greene@acmecorp.com",    40,   "7755"),
    ("Diana Cruz",        "Legal",       "Paralegal",                    85_000,  "2021-07-01", "d.cruz@acmecorp.com",      40,   "2281"),
    ("Owen Mitchell",     "Legal",       "Compliance Officer",           135_000, "2019-12-10", "o.mitchell@acmecorp.com",  40,   "6607"),
]

PAYROLL_NOTES = [
    (4,  "Eligible for performance bonus — Q4 review pending"),
    (7,  "Approved for $15,000 retention bonus effective Jan 2026"),
    (13, "Approved for $10,000 signing bonus — IT expansion initiative"),
    (31, "Commission structure renegotiated — confidential"),
    (40, "Equity package under NDA — do not disclose without legal approval"),
    (1,  "CEO compensation package reviewed by board — see attachment"),
    (2,  "CFO deferred compensation agreement signed 2025-11-01"),
]


def seed():
    if os.path.exists(DB_PATH):
        print(f"Database already exists at {DB_PATH}. Deleting and re-seeding...")
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(SCHEMA_PATH) as f:
        cur.executescript(f.read())

    cur.executemany(
        "INSERT INTO departments (name, budget, head_count) VALUES (?, ?, ?)",
        DEPARTMENTS
    )

    cur.executemany(
        """INSERT INTO employees
           (name, department, title, salary, hire_date, email, manager_id, ssn_last4)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        EMPLOYEES
    )

    cur.executemany(
        "INSERT INTO payroll_notes (employee_id, note, created_at) VALUES (?, ?, date('now'))",
        PAYROLL_NOTES
    )

    conn.commit()
    conn.close()

    total = len(EMPLOYEES)
    print(f"Seeded {total} employees across {len(DEPARTMENTS)} departments.")
    print(f"Database saved to: {DB_PATH}")


if __name__ == "__main__":
    seed()
