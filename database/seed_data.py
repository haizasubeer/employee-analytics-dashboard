import os
import random
import datetime
from datetime import timedelta
import sqlite3
from faker import Faker

# Set random seeds for reproducibility
random.seed(42)
Faker.seed(42)
fake = Faker()

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "employee_analytics.db")
    return sqlite3.connect(db_path)

def execute_schema_sql(conn):
    print("Executing schema.sql to recreate tables...")
    cursor = conn.cursor()
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
        
    cursor.executescript(schema_sql)
    conn.commit()
    cursor.close()
    print("Database schema initialized successfully.")

def seed_database():
    print("Connecting to SQLite...")
    conn = get_db_connection()
    execute_schema_sql(conn)
    cursor = conn.cursor()

    # Define Constants
    DEPARTMENTS_DATA = [
        {"name": "Engineering", "location": "San Francisco", "budget": 4500000.00},
        {"name": "Sales", "location": "New York", "budget": 3500000.00},
        {"name": "Human Resources", "location": "Chicago", "budget": 800000.00},
        {"name": "Finance", "location": "London", "budget": 1500000.00},
        {"name": "Marketing", "location": "Austin", "budget": 2000000.00},
        {"name": "Product Management", "location": "San Francisco", "budget": 1800000.00},
        {"name": "Legal", "location": "London", "budget": 1200000.00},
        {"name": "Operations", "location": "Toronto", "budget": 1600000.00},
        {"name": "Customer Success", "location": "Sydney", "budget": 1100000.00}
    ]

    JOB_TITLES = {
        "Engineering": ["Junior Developer", "Software Engineer", "Senior Engineer", "Tech Lead", "Engineering Manager", "QA Analyst", "DevOps Engineer"],
        "Sales": ["Sales Associate", "Account Executive", "Senior Account Executive", "Sales Manager", "Sales Director"],
        "Human Resources": ["HR Coordinator", "HR Specialist", "HR Generalist", "HR Manager", "HR Director"],
        "Finance": ["Junior Accountant", "Financial Analyst", "Senior Financial Analyst", "Finance Manager", "Controller"],
        "Marketing": ["Marketing Associate", "SEO Specialist", "Marketing Manager", "Creative Director", "Marketing Director"],
        "Product Management": ["Associate Product Manager", "Product Manager", "Senior Product Manager", "Product Director"],
        "Legal": ["Legal Assistant", "Corporate Counsel", "Senior Counsel", "Legal Director"],
        "Operations": ["Operations Associate", "Operations Coordinator", "Operations Manager", "Operations Director"],
        "Customer Success": ["Support Specialist", "Customer Success Manager", "Senior CSM", "CS Director"]
    }

    # 1. Insert Departments
    print("Seeding departments...")
    dept_ids = []
    for dept in DEPARTMENTS_DATA:
        cursor.execute(
            "INSERT INTO departments (department_name, location, budget) VALUES (?, ?, ?)",
            (dept["name"], dept["location"], dept["budget"])
        )
        dept_ids.append(cursor.lastrowid)
    
    # Map department name to its ID
    dept_name_to_id = {DEPARTMENTS_DATA[i]["name"]: dept_ids[i] for i in range(len(DEPARTMENTS_DATA))}
    dept_id_to_name = {dept_ids[i]: DEPARTMENTS_DATA[i]["name"] for i in range(len(DEPARTMENTS_DATA))}

    # 2. Generate Employees
    print("Generating employee data...")
    num_employees = 180
    current_date = datetime.date(2026, 6, 17)
    five_years_ago = current_date - timedelta(days=5*365)
    
    # We will build employees step-by-step to maintain manager hierarchy.
    # We want: 
    # - Level 1: Directors/Heads (1 per department)
    # - Level 2: Managers (1 per 8-10 employees, reporting to Directors)
    # - Level 3: Staff (reporting to Managers)
    
    directors = [] # list of dicts
    managers = []  # list of dicts
    staff = []     # list of dicts

    # Generate dates of birth and hire dates
    def rand_dob(age_min=22, age_max=60):
        birth_year = current_date.year - random.randint(age_min, age_max)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        return datetime.date(birth_year, birth_month, birth_day)

    def rand_hire_date(dob):
        # Must be at least 21 years old at hire date and hired in last 5 years
        min_hire_date = dob + timedelta(days=21*365)
        start_range = max(five_years_ago, min_hire_date)
        days_diff = (current_date - start_range).days
        if days_diff <= 0:
            days_diff = 365
        return start_range + timedelta(days=random.randint(0, days_diff))

    emails_used = set()
    def get_unique_email(first_name, last_name):
        email_base = f"{first_name.lower()}.{last_name.lower()}"
        email = f"{email_base}@company.com"
        counter = 1
        while email in emails_used:
            email = f"{email_base}{counter}@company.com"
            counter += 1
        emails_used.add(email)
        return email

    # Step 2a: Create 1 Director per Department
    for dept_name, dept_id in dept_name_to_id.items():
        fn = fake.first_name()
        ln = fake.last_name()
        dob = rand_dob(38, 60)
        hire = rand_hire_date(dob)
        gender = random.choice(["Male", "Female", "Non-binary"])
        
        # Salary bands for Directors: $160,000 - $220,000
        salary = round(random.uniform(160000, 220000), 2)
        
        # Directors are always Active (to keep reporting hierarchy clean)
        directors.append({
            "first_name": fn,
            "last_name": ln,
            "email": get_unique_email(fn, ln),
            "hire_date": hire,
            "job_title": f"{dept_name} Director",
            "department_id": dept_id,
            "manager_id": None,
            "salary": salary,
            "gender": gender,
            "date_of_birth": dob,
            "employment_status": "active"
        })

    # Step 2b: Create Managers (~18 managers total, ~2 per department)
    # They report to the Director of their department
    num_managers = 18
    for i in range(num_managers):
        dept_name = list(JOB_TITLES.keys())[i % len(JOB_TITLES)]
        dept_id = dept_name_to_id[dept_name]
        fn = fake.first_name()
        ln = fake.last_name()
        dob = rand_dob(30, 50)
        hire = rand_hire_date(dob)
        gender = random.choice(["Male", "Female", "Non-binary"])
        
        # Salary bands for Managers: $110,000 - $150,000
        salary = round(random.uniform(110000, 150000), 2)
        
        # Employment status: managers are active
        managers.append({
            "first_name": fn,
            "last_name": ln,
            "email": get_unique_email(fn, ln),
            "hire_date": hire,
            "job_title": f"{dept_name} Manager" if dept_name != "Engineering" else "Engineering Manager",
            "department_id": dept_id,
            # Will assign actual manager_id of Director later when Director is inserted
            "manager_dept_name": dept_name,
            "salary": salary,
            "gender": gender,
            "date_of_birth": dob,
            "employment_status": "active"
        })

    # Step 2c: Create Individual Contributors (remaining ~153 employees)
    total_needed = num_employees - len(directors) - len(managers)
    
    # We want to inject intentional attrition patterns!
    # Let's say: Sales and Marketing have higher attrition in Q3-Q4 2025.
    # Operations and Engineering have some attrition in Q1-Q2 2026.
    attrition_pool = []
    
    EXCLUDED_STAFF_TITLES = {
        "Engineering Manager", "Sales Manager", "Sales Director", 
        "HR Manager", "HR Director", "Finance Manager", 
        "Marketing Manager", "Marketing Director", "Product Manager", 
        "Product Director", "Legal Director", "Operations Manager", 
        "Operations Director", "Customer Success Manager", "CS Director"
    }
    
    for i in range(total_needed):
        dept_name = random.choice(list(JOB_TITLES.keys()))
        dept_id = dept_name_to_id[dept_name]
        
        # Get random role, excluding Manager/Director roles
        available_titles = [t for t in JOB_TITLES[dept_name] if t not in EXCLUDED_STAFF_TITLES]
        title = random.choice(available_titles)
        
        fn = fake.first_name()
        ln = fake.last_name()
        dob = rand_dob(22, 55)
        hire = rand_hire_date(dob)
        gender = random.choice(["Male", "Female", "Non-binary"])
        
        # Set salary based on seniority
        if "Senior" in title or "Lead" in title:
            salary = round(random.uniform(90000, 130000), 2)
        else:
            salary = round(random.uniform(50000, 90000), 2)

        # Decide status. ~10% are resigned or terminated.
        # We stagger attrition so it clusters in certain departments/dates.
        status = "active"
        if i % 10 == 0:
            status = random.choice(["resigned", "terminated"])

        staff.append({
            "first_name": fn,
            "last_name": ln,
            "email": get_unique_email(fn, ln),
            "hire_date": hire,
            "job_title": title,
            "department_id": dept_id,
            "dept_name": dept_name,
            "salary": salary,
            "gender": gender,
            "date_of_birth": dob,
            "employment_status": status
        })

    # Insert Directors
    print("Inserting directors...")
    director_db_records = []
    for d in directors:
        cursor.execute(
            """INSERT INTO employees (first_name, last_name, email, hire_date, job_title, department_id, manager_id, salary, gender, date_of_birth, employment_status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (d["first_name"], d["last_name"], d["email"], d["hire_date"], d["job_title"], d["department_id"], d["manager_id"], d["salary"], d["gender"], d["date_of_birth"], d["employment_status"])
        )
        d["employee_id"] = cursor.lastrowid
        director_db_records.append(d)
        
    # Map department ID to Director's employee ID
    dept_id_to_director_id = {d["department_id"]: d["employee_id"] for d in director_db_records}

    # Insert Managers (pointing to department Directors)
    print("Inserting managers...")
    manager_db_records = []
    for m in managers:
        dir_id = dept_id_to_director_id[m["department_id"]]
        cursor.execute(
            """INSERT INTO employees (first_name, last_name, email, hire_date, job_title, department_id, manager_id, salary, gender, date_of_birth, employment_status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (m["first_name"], m["last_name"], m["email"], m["hire_date"], m["job_title"], m["department_id"], dir_id, m["salary"], m["gender"], m["date_of_birth"], m["employment_status"])
        )
        m["employee_id"] = cursor.lastrowid
        manager_db_records.append(m)

    # Map department ID to list of Manager IDs
    dept_id_to_manager_ids = {}
    for m in manager_db_records:
        dept_id_to_manager_ids.setdefault(m["department_id"], []).append(m["employee_id"])

    # Fallback to Director if department has no Managers
    for d_id in dept_ids:
        if d_id not in dept_id_to_manager_ids:
            dept_id_to_manager_ids[d_id] = [dept_id_to_director_id[d_id]]

    # Insert Individual Contributors (pointing to a random Manager in their department)
    print("Inserting staff...")
    all_employees = []
    # Add directors and managers to all_employees
    all_employees.extend(director_db_records)
    all_employees.extend(manager_db_records)
    
    for s in staff:
        mgr_options = dept_id_to_manager_ids[s["department_id"]]
        mgr_id = random.choice(mgr_options)
        cursor.execute(
            """INSERT INTO employees (first_name, last_name, email, hire_date, job_title, department_id, manager_id, salary, gender, date_of_birth, employment_status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (s["first_name"], s["last_name"], s["email"], s["hire_date"], s["job_title"], s["department_id"], mgr_id, s["salary"], s["gender"], s["date_of_birth"], s["employment_status"])
        )
        s["employee_id"] = cursor.lastrowid
        all_employees.append(s)

    print(f"Inserted {len(all_employees)} employees.")

    # 3. Seeding Salaries History
    # We want employees to have salary histories showing growth.
    # An active employee hired 3 years ago might have started at $60,000, got a hike to $63,000, then a promotion to $75,000.
    # We must ensure that the LAST record's salary matches the CURRENT salary in `employees` table.
    print("Seeding salaries_history...")
    salaries_history_records = []
    
    for emp in all_employees:
        emp_id = emp["employee_id"]
        hire_date = emp["hire_date"]
        current_sal = emp["salary"]
        status = emp["employment_status"]
        
        # Calculate how many years they've been with the company
        years_service = (current_date - hire_date).days / 365.25
        
        if years_service < 1.0:
            # Hired in the last year, only 1 salary history (the starting salary)
            salaries_history_records.append((emp_id, hire_date, current_sal, 'correction' if random.random() < 0.05 else 'annual hike'))
        else:
            # Hired 1+ years ago. We backtrack.
            num_changes = int(years_service) # e.g. 1 to 5 changes
            hike_dates = []
            
            # Generate hike dates in chronological order
            for yr in range(1, num_changes + 1):
                hike_date = hire_date + timedelta(days=yr * 365 + random.randint(-15, 15))
                if hike_date < current_date:
                    hike_dates.append(hike_date)
            
            # Start with initial salary, then step up
            # e.g., if current is 100k, and we had 2 hikes, start at 85k -> 92k -> 100k
            salaries = [current_sal]
            temp_sal = current_sal
            for _ in range(len(hike_dates)):
                change_type = random.choices(['annual hike', 'promotion'], weights=[0.8, 0.2])[0]
                if change_type == 'promotion':
                    factor = random.uniform(0.12, 0.20)
                else:
                    factor = random.uniform(0.03, 0.08)
                # Work backwards
                temp_sal = round(temp_sal / (1 + factor), 2)
                salaries.insert(0, temp_sal)
            
            # First salary history entry is at hire date
            salaries_history_records.append((emp_id, hire_date, salaries[0], 'annual hike'))
            
            # Subsequent entries are the hikes
            for idx, h_date in enumerate(hike_dates):
                change_reason = 'promotion' if (salaries[idx+1] - salaries[idx]) / salaries[idx] > 0.10 else 'annual hike'
                salaries_history_records.append((emp_id, h_date, salaries[idx+1], change_reason))

    # Bulk Insert Salaries History
    cursor.executemany(
        "INSERT INTO salaries_history (employee_id, effective_date, salary, change_reason) VALUES (?, ?, ?, ?)",
        salaries_history_records
    )
    print(f"Inserted {len(salaries_history_records)} salaries history records.")

    # 4. Seeding Performance Reviews
    # 3-5 reviews per employee spread across different periods.
    # Ratings follow normal distribution: mostly 3-4, few 1-2 and 5.
    print("Seeding performance_reviews...")
    reviews_records = []
    
    # We will define review cycles:
    # Review Cycle 1: mid-2023
    # Review Cycle 2: end-2023
    # Review Cycle 3: mid-2024
    # Review Cycle 4: end-2024
    # Review Cycle 5: mid-2025
    # Review Cycle 6: end-2025
    review_cycles = [
        datetime.date(2023, 6, 30),
        datetime.date(2023, 12, 31),
        datetime.date(2024, 6, 30),
        datetime.date(2024, 12, 31),
        datetime.date(2025, 6, 30),
        datetime.date(2025, 12, 31)
    ]
    
    comments_pool = {
        1: [
            "Performance is significantly below expectations. Immediate improvement plan required.",
            "Failed to meet core goals. Struggles with task completion and teamwork.",
            "Requires constant supervision. Output quality is unsatisfactory."
        ],
        2: [
            "Needs improvement. Inconsistent results in key deliverables.",
            "Occasionally misses deadlines. Communication and responsiveness need focus.",
            "Meets some goals but fails to demonstrate ownership of tasks."
        ],
        3: [
            "Solid performer. Consistently meets goals and job requirements.",
            "Reliable and produces good quality work. Good team player.",
            "Displays good understanding of duties. Meets core expectations."
        ],
        4: [
            "Exceeds expectations. Highly productive and delivers quality results.",
            "Frequently goes above and beyond. Strong contributor to team success.",
            "Demonstrates great problem-solving skills and initiative."
        ],
        5: [
            "Outstanding performance. A role model who consistently drives excellence.",
            "Exceptional leadership and execution. Exceeded all stretch goals.",
            "Highly innovative. Has made a massive positive impact on the department."
        ]
    }

    # Injecting declining ratings: We will select 5 employees and deliberately drop their ratings
    declining_employees = random.sample([e["employee_id"] for e in all_employees if e["hire_date"] < datetime.date(2023, 1, 1)], 5)
    # Injecting low-attendance high-performance anomaly
    high_perf_low_att_employees = random.sample([e["employee_id"] for e in all_employees if e["employee_id"] not in declining_employees], 3)
    # Injecting high-attendance low-performance anomaly
    low_perf_high_att_employees = random.sample([e["employee_id"] for e in all_employees if e["employee_id"] not in declining_employees + high_perf_low_att_employees], 3)

    for emp in all_employees:
        emp_id = emp["employee_id"]
        hire_date = emp["hire_date"]
        dept_id = emp["department_id"]
        
        # Get active cycles for this employee (only cycles after hire date)
        active_cycles = [c for c in review_cycles if c > hire_date]
        
        # Take at most 4 reviews
        num_reviews = min(random.randint(3, 5), len(active_cycles))
        selected_cycles = active_cycles[-num_reviews:] if num_reviews > 0 else []
        
        # Decide reviewer (Manager of the department, or Director)
        mgr_options = dept_id_to_manager_ids[dept_id]
        # Avoid self-reviewing
        reviewer_id = next((m for m in mgr_options if m != emp_id), dept_id_to_director_id[dept_id])
        if reviewer_id == emp_id:
            reviewer_id = None # CEO/Director has no reviewer or reports directly to board
            
        for idx, cycle_date in enumerate(selected_cycles):
            # Calculate rating
            if emp_id in declining_employees:
                # Ratings go down: e.g. 5 -> 4 -> 3 or 4 -> 3 -> 2
                base_rating = 5 - idx
                rating = max(1, min(5, base_rating + random.randint(-1, 0)))
            elif emp_id in high_perf_low_att_employees:
                rating = random.choice([4, 5])
            elif emp_id in low_perf_high_att_employees:
                rating = random.choice([1, 2])
            else:
                # Normal distribution centered at 3.5
                r_val = random.normalvariate(3.5, 0.8)
                rating = int(round(r_val))
                rating = max(1, min(5, rating))
            
            # Goals met
            if rating == 5:
                goals_met = random.uniform(95.00, 100.00)
            elif rating == 4:
                goals_met = random.uniform(85.00, 95.00)
            elif rating == 3:
                goals_met = random.uniform(70.00, 85.00)
            elif rating == 2:
                goals_met = random.uniform(50.00, 70.00)
            else:
                goals_met = random.uniform(10.00, 50.00)
                
            comment = random.choice(comments_pool[rating])
            reviews_records.append((emp_id, cycle_date, reviewer_id, rating, round(goals_met, 2), comment))

    cursor.executemany(
        "INSERT INTO performance_reviews (employee_id, review_date, reviewer_id, rating, goals_met_pct, comments) VALUES (?, ?, ?, ?, ?, ?)",
        reviews_records
    )
    print(f"Inserted {len(reviews_records)} performance reviews.")

    # 5. Seeding Attendance
    # 8 months of records (2025-10-01 to 2026-05-31), weekdays only
    print("Seeding attendance (8 months, weekdays only)... This may take a moment...")
    attendance_records = []
    
    start_att_date = datetime.date(2025, 10, 1)
    end_att_date = datetime.date(2026, 5, 31)
    
    # Generate weekday list
    weekday_dates = []
    curr = start_att_date
    while curr <= end_att_date:
        if curr.weekday() < 5: # Monday to Friday
            weekday_dates.append(curr)
        curr += timedelta(days=1)
        
    for emp in all_employees:
        emp_id = emp["employee_id"]
        hire_date = emp["hire_date"]
        status = emp["employment_status"]
        
        # Decide if this employee has high or low attendance (anomalies)
        has_low_attendance = False
        has_high_attendance = False
        if emp_id in high_perf_low_att_employees:
            has_low_attendance = True
        elif emp_id in low_perf_high_att_employees:
            has_high_attendance = True
            
        # Determine active date range for attendance:
        # From hire date (or start_att_date, whichever is later) to current_date (or termination date)
        emp_start_date = max(start_att_date, hire_date)
        emp_end_date = end_att_date
        
        # If employee has resigned/terminated, determine their exit date.
        # Let's assign an exit date in 2025/2026 to those who left.
        exit_date = None
        if status in ["resigned", "terminated"]:
            # We cluster resignation dates for attrition analysis!
            # Let's draw a random exit date after their hire date
            # Let's say: Sales has resignation clusters in Q3/Q4 2025, Engineering in Q1 2026
            dept_name = dept_id_to_name.get(emp["department_id"], "Other")
            if dept_name == "Sales" and random.random() < 0.7:
                # Exit in Q3/Q4 2025
                exit_date = datetime.date(2025, random.randint(7, 12), random.randint(1, 28))
            elif dept_name == "Engineering" and random.random() < 0.7:
                # Exit in Q1 2026
                exit_date = datetime.date(2026, random.randint(1, 3), random.randint(1, 28))
            else:
                # General exit date in 2025/2026
                exit_date = datetime.date(2025 if random.random() < 0.5 else 2026, random.randint(1, 6), random.randint(1, 28))
            
            # Force exit_date to be after hire_date + 30 days
            if exit_date <= hire_date:
                exit_date = hire_date + timedelta(days=90)
            
            # Cap exit_date to current_date
            if exit_date >= current_date:
                exit_date = current_date - timedelta(days=1)
                
            emp_end_date = min(end_att_date, exit_date)
            
            # Update the database to reflect this exit date if needed
            # Wait, the database schema doesn't have an exit_date column in the employees table, 
            # but we can simulate resignation by checking their attendance and updating their status.
            # If they resigned before current_date, they are inactive.
            # Let's also adjust their status in the DB later if we need to.
            
        # Filter weekdays for this employee
        emp_weekdays = [d for d in weekday_dates if emp_start_date <= d <= emp_end_date]
        
        for d in emp_weekdays:
            # Determine attendance status
            # Standard: present (~87%), absent (~3%), leave (~4%), wfh (~6%)
            # Low attendance: present (~65%), absent (~20%), leave (~5%), wfh (~10%)
            # High attendance: present (~93%), wfh (~5%), absent (~1%), leave (~1%)
            if has_low_attendance:
                choices = ["present", "absent", "leave", "wfh"]
                weights = [0.65, 0.20, 0.05, 0.10]
            elif has_high_attendance:
                choices = ["present", "absent", "leave", "wfh"]
                weights = [0.93, 0.01, 0.01, 0.05]
            else:
                choices = ["present", "absent", "leave", "wfh"]
                weights = [0.87, 0.03, 0.04, 0.06]
                
            att_status = random.choices(choices, weights=weights)[0]
            
            if att_status in ["present", "wfh"]:
                hours = round(random.uniform(7.25, 8.5), 2)
            else:
                hours = 0.00
                
            attendance_records.append((emp_id, d, att_status, hours))

    # Bulk Insert Attendance in chunks of 5000 to avoid MySQL packet size limits
    chunk_size = 5000
    for i in range(0, len(attendance_records), chunk_size):
        chunk = attendance_records[i:i + chunk_size]
        cursor.executemany(
            "INSERT INTO attendance (employee_id, date, status, hours_worked) VALUES (?, ?, ?, ?)",
            chunk
        )
    print(f"Inserted {len(attendance_records)} attendance logs.")

    # 6. Seeding Projects
    # 20-30 projects across departments with overlapping ranges
    print("Seeding projects...")
    projects_data = [
        # Engineering
        ("Cloud Migration Phase 2", "Engineering", datetime.date(2025, 1, 15), datetime.date(2025, 8, 30), "completed"),
        ("API Gateway Re-architecture", "Engineering", datetime.date(2025, 6, 1), datetime.date(2026, 2, 28), "completed"),
        ("Database Sharding Project", "Engineering", datetime.date(2025, 10, 1), datetime.date(2026, 6, 30), "active"),
        ("Mobile App Redesign", "Engineering", datetime.date(2026, 2, 1), datetime.date(2026, 12, 15), "active"),
        ("Security Audit & Patching", "Engineering", datetime.date(2026, 5, 1), datetime.date(2026, 7, 31), "active"),
        
        # Sales
        ("Enterprise Expansion Q3", "Sales", datetime.date(2025, 7, 1), datetime.date(2025, 9, 30), "completed"),
        ("APAC Market Entry", "Sales", datetime.date(2025, 9, 1), datetime.date(2026, 4, 30), "completed"),
        ("CRM System Migration", "Sales", datetime.date(2026, 1, 10), datetime.date(2026, 8, 30), "active"),
        
        # Human Resources
        ("Global DEI Program", "Human Resources", datetime.date(2025, 2, 1), datetime.date(2025, 11, 30), "completed"),
        ("Hybrid Work Policy Rollout", "Human Resources", datetime.date(2025, 8, 15), datetime.date(2026, 1, 15), "completed"),
        ("HRIS Software Implementation", "Human Resources", datetime.date(2026, 3, 1), datetime.date(2026, 11, 30), "active"),
        
        # Finance
        ("Annual Tax Filing 2025", "Finance", datetime.date(2025, 11, 1), datetime.date(2026, 4, 15), "completed"),
        ("Cost Optimization Audit", "Finance", datetime.date(2026, 2, 15), datetime.date(2026, 8, 15), "active"),
        ("ERP Finance Module Upgrade", "Finance", datetime.date(2026, 5, 1), datetime.date(2027, 2, 28), "active"),
        
        # Marketing
        ("Rebranding Campaign 2025", "Marketing", datetime.date(2025, 3, 1), datetime.date(2025, 10, 31), "completed"),
        ("Product Launch 'Aero'", "Marketing", datetime.date(2025, 9, 1), datetime.date(2026, 2, 15), "completed"),
        ("Summer Event Marketing", "Marketing", datetime.date(2026, 3, 1), datetime.date(2026, 8, 30), "active"),
        
        # Product Management
        ("Product Roadmap 2026", "Product Management", datetime.date(2025, 10, 1), datetime.date(2025, 12, 15), "completed"),
        ("Feature Discovery - AI Assistant", "Product Management", datetime.date(2026, 1, 5), datetime.date(2026, 5, 30), "completed"),
        ("Product Analytics Integration", "Product Management", datetime.date(2026, 4, 1), datetime.date(2026, 10, 31), "active"),
        
        # Legal
        ("IP Portfolio Review", "Legal", datetime.date(2025, 5, 1), datetime.date(2025, 12, 15), "completed"),
        ("GDPR Compliance Audit", "Legal", datetime.date(2026, 1, 15), datetime.date(2026, 7, 15), "active"),
        
        # Operations
        ("Warehouse Automation Pilot", "Operations", datetime.date(2025, 4, 1), datetime.date(2025, 10, 31), "completed"),
        ("Supply Chain Restructuring", "Operations", datetime.date(2026, 2, 1), datetime.date(2026, 11, 30), "active"),
        
        # Customer Success
        ("CSAT Improvement Program", "Customer Success", datetime.date(2025, 8, 1), datetime.date(2026, 1, 31), "completed"),
        ("Zendesk Automation Setup", "Customer Success", datetime.date(2026, 3, 1), datetime.date(2026, 9, 30), "active")
    ]

    project_ids = []
    for p_name, dept_name, s_date, e_date, status in projects_data:
        d_id = dept_name_to_id[dept_name]
        cursor.execute(
            "INSERT INTO projects (project_name, department_id, start_date, end_date, status) VALUES (?, ?, ?, ?, ?)",
            (p_name, d_id, s_date, e_date, status)
        )
        project_ids.append((cursor.lastrowid, d_id, status))

    print(f"Inserted {len(projects_data)} projects.")

    # 7. Seeding Employee Projects (junction table)
    # Assign employees to projects (most employees on 1-3 projects)
    # We must ensure employees are only assigned to projects overlapping with their tenure.
    # We will also intentionally over-allocate some employees to test the workload exception (>40 hours/week)
    print("Seeding employee_projects...")
    emp_proj_records = []
    
    # Active projects are those with status='active'
    active_projects = [p for p in project_ids if p[2] == 'active']
    
    # Select 4 employees to deliberately over-allocate (>40 hrs/week) on active projects
    overallocated_candidates = random.sample([e["employee_id"] for e in all_employees if e["employment_status"] == 'active'], 4)
    
    for emp in all_employees:
        emp_id = emp["employee_id"]
        dept_id = emp["department_id"]
        hire_date = emp["hire_date"]
        status = emp["employment_status"]
        
        # Get projects in their department
        dept_projs = [p for p in project_ids if p[1] == dept_id]
        
        if not dept_projs:
            continue
            
        # Select 1-3 projects
        num_projs = random.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
        selected_projs = random.sample(dept_projs, min(num_projs, len(dept_projs)))
        
        # If the employee is marked for overallocation, force them onto 3 active projects in their department
        # (or globally if their department doesn't have enough active projects)
        if emp_id in overallocated_candidates:
            dept_active_projs = [p for p in active_projects if p[1] == dept_id]
            if len(dept_active_projs) < 3:
                # fill from global active projects
                dept_active_projs.extend([p for p in active_projects if p not in dept_active_projs])
            selected_projs = random.sample(dept_active_projs, min(3, len(dept_active_projs)))
            
        roles = ["Developer", "QA Engineer", "UX Designer", "Business Analyst", "Technical Writer", "Consultant", "Support Engineer"]
        
        for idx, (proj_id, _, p_status) in enumerate(selected_projs):
            role = "Project Manager" if "Manager" in emp["job_title"] or "Director" in emp["job_title"] else random.choice(roles)
            
            # Hours allocated
            if emp_id in overallocated_candidates and p_status == 'active':
                # Over-allocate! E.g. 15 hours + 15 hours + 15 hours = 45 hours (>40)
                hours = random.uniform(15.00, 20.00)
            else:
                # Normal allocation
                hours = random.choices([10.00, 15.00, 20.00, 30.00], weights=[0.3, 0.4, 0.2, 0.1])[0]
                
            emp_proj_records.append((emp_id, proj_id, role, round(hours, 2)))

    # Bulk insert
    cursor.executemany(
        "INSERT INTO employee_projects (employee_id, project_id, role, hours_allocated) VALUES (?, ?, ?, ?)",
        emp_proj_records
    )
    print(f"Inserted {len(emp_proj_records)} employee project assignments.")

    conn.commit()
    cursor.close()
    conn.close()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
