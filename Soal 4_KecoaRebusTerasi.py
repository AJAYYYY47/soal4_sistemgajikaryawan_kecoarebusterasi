import os

# === 1. KONSTANTA & LIST WAJIB ===
# Aturan penggajian bulanan (ubah di sini saat demo)
WORKING_DAYS = 22
TRANSPORT_RATE = 25000
OVERTIME_RATE = 30000
MAX_OVERTIME_HOURS = 20
LATE_PENALTY = 20000
SP1_LATE_THRESHOLD = 3
ATTENDANCE_BONUS = 300000
BPJS_RATE = 0.02

# Lokasi file .txt di folder yang sama dengan skrip
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_karyawan.txt")

# Data jabatan: [nama_jabatan, gaji_pokok, tunjangan_jabatan]
positions = [
    ["Staff", 4400000, 500000],
    ["Supervisor", 6600000, 1000000],
    ["Manager", 11000000, 2500000],
]


# === 2. DATA AWAL & FILE .TXT ===
def format_rupiah(amount):
    """Format integer amount as Rupiah with dot thousand separators (e.g., Rp4.400.000)."""
    return f"Rp{int(round(amount)):,}".replace(",", ".")


def get_default_employees():
    """Return initial employee list as specified in Bagian C."""
    return [
        ["E001", "Andi", 0, 22, 0, 10],
        ["E002", "Siti", 1, 20, 2, 0],
        ["E003", "Budi", 0, 18, 5, 25],
        ["E004", "Rina", 2, 22, 1, 0],
        ["E005", "Dewi", 0, 21, 0, 4],
    ]


def load_employees(filepath):
    """Load employees from .txt file if it exists; otherwise use default data."""
    if not os.path.exists(filepath):
        return get_default_employees()

    loaded_employees = []
    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split("|")
            if len(parts) != 6:
                continue
            emp_id = parts[0].strip().upper()
            name = parts[1].strip()
            try:
                pos_idx = int(parts[2])
                days_present = int(parts[3])
                late_count = int(parts[4])
                overtime_hours = int(parts[5])
            except ValueError:
                continue
            if pos_idx < 0 or pos_idx >= len(positions):
                continue
            loaded_employees.append(
                [emp_id, name, pos_idx, days_present, late_count, overtime_hours]
            )

    return loaded_employees


def save_employees(filepath, employees):
    """Save all employee records to a .txt file."""
    with open(filepath, "w", encoding="utf-8") as file:
        for emp in employees:
            row = f"{emp[0]}|{emp[1]}|{emp[2]}|{emp[3]}|{emp[4]}|{emp[5]}\n"
            file.write(row)


# === 3. VALIDASI INPUT ===
# Loop ulang sampai user memasukkan bilangan bulat valid sesuai rentang (anti-crash)
def get_valid_int(prompt, min_val, max_val):
    """Prompt user for a valid integer within [min_val, max_val] without crashing."""
    while True:
        raw_input = input(prompt).strip()
        try:
            value = int(raw_input)
        except ValueError:
            print("Input tidak valid! Harap masukkan angka bulat.")
            continue

        if value < min_val or value > max_val:
            print(f"Nilai harus berada di antara {min_val} sampai {max_val}.")
            continue

        return value


def get_non_empty_text(prompt):
    """Prompt until user enters non-empty text."""
    while True:
        text = input(prompt).strip()
        if not text:
            print("Input tidak boleh kosong!")
            continue
        return text


def find_employee_index(employees, emp_id):
    """Return index of employee matching emp_id (case-insensitive), or -1 if not found."""
    target = emp_id.strip().upper()
    for index, emp in enumerate(employees):
        if emp[0] == target:
            return index
    return -1


def get_valid_employee_id(employees):
    """Validate new employee ID: format E followed by 3 digits and not yet used."""
    while True:
        emp_id = input("Masukkan ID Karyawan (format E001): ").strip().upper()
        if len(emp_id) != 4 or emp_id[0] != "E" or not emp_id[1:].isdigit():
            print("Format ID salah! Harus diawali huruf 'E' diikuti 3 angka (contoh: E006).")
            continue
        if find_employee_index(employees, emp_id) != -1:
            print(f"ID {emp_id} sudah terdaftar! Gunakan ID lain.")
            continue
        return emp_id


# === 4. LOGIKA PERHITUNGAN ===
# Satu function terpusat untuk slip gaji (Menu 4) dan rekap (Menu 5)
def calculate_salary(employee):
    """
    Calculate all salary components for an employee following Bagian E rules.
    Used by both print_payslip() and show_payroll_recap() for consistency.
    """
    _, _, pos_idx, days_present, late_count, overtime_hours = employee
    position_name, base_salary, position_allowance = positions[pos_idx]

    absent_days = WORKING_DAYS - days_present
    absent_deduction = round(absent_days * (base_salary / WORKING_DAYS))

    # Tunjangan: >=20 hari penuh, 15-19 hari 50%, <15 hari 0%
    if days_present >= 20:
        allowance_pct = 100
        allowance = position_allowance
    elif days_present >= 15:
        allowance_pct = 50
        allowance = round(position_allowance * 0.5)
    else:
        allowance_pct = 0
        allowance = 0

    transport = days_present * TRANSPORT_RATE

    # Manager tidak mendapat lembur; jabatan lain maksimal 20 jam dibayar
    if position_name == "Manager":
        paid_overtime = 0
        overtime_pay = 0
    else:
        paid_overtime = min(overtime_hours, MAX_OVERTIME_HOURS)
        overtime_pay = paid_overtime * OVERTIME_RATE

    late_deduction = late_count * LATE_PENALTY
    has_sp1 = late_count > SP1_LATE_THRESHOLD

    has_bonus = days_present == WORKING_DAYS and late_count == 0
    bonus = ATTENDANCE_BONUS if has_bonus else 0

    bpjs = round(base_salary * BPJS_RATE)

    gross = base_salary + allowance + transport + overtime_pay + bonus
    deductions = absent_deduction + late_deduction + bpjs
    net_salary = gross - deductions

    return {
        "position_name": position_name,
        "base_salary": base_salary,
        "absent_days": absent_days,
        "absent_deduction": absent_deduction,
        "allowance_pct": allowance_pct,
        "allowance": allowance,
        "transport": transport,
        "overtime_hours": overtime_hours,
        "paid_overtime": paid_overtime,
        "overtime_pay": overtime_pay,
        "late_count": late_count,
        "late_deduction": late_deduction,
        "has_sp1": has_sp1,
        "has_bonus": has_bonus,
        "bonus": bonus,
        "bpjs": bpjs,
        "gross": gross,
        "deductions": deductions,
        "net_salary": net_salary,
    }


def update_payslip_record(payslips, emp_id, gross, deductions, net_salary):
    """Update existing payslip row for emp_id or append a new one."""
    for row in payslips:
        if row[0] == emp_id:
            row[1] = gross
            row[2] = deductions
            row[3] = net_salary
            return
    payslips.append([emp_id, gross, deductions, net_salary])


# === 5. FITUR MENU ===
def show_menu():
    """Display main application menu."""
    print("\n=== SISTEM PENGGAJIAN KARYAWAN ===")
    print("1. Lihat karyawan")
    print("2. Tambah karyawan")
    print("3. Input / ubah presensi")
    print("4. Cetak slip gaji")
    print("5. Rekap penggajian")
    print("6. Cari karyawan (Bonus)")
    print("0. Keluar")


def display_employees(employees):
    """Print formatted table of all employees and their attendance data."""
    if not employees:
        print("\nData karyawan masih kosong.")
        return

    print("\n" + "-" * 68)
    print(
        f"{'ID':<6} {'Nama':<14} {'Jabatan':<12} {'Hadir':>6} "
        f"{'Terlambat':>10} {'Lembur (jam)':>13}"
    )
    print("-" * 68)

    for emp in employees:
        emp_id, name, pos_idx, days_present, late_count, overtime_hours = emp
        pos_name = positions[pos_idx][0]
        print(
            f"{emp_id:<6} {name:<14} {pos_name:<12} {days_present:>6} "
            f"{late_count:>10} {overtime_hours:>13}"
        )

    print("-" * 68)


def add_employee(employees):
    """Add a new employee with validated ID, name, position, and zeroed attendance."""
    print("\n--- Tambah Karyawan ---")
    emp_id = get_valid_employee_id(employees)
    name = get_non_empty_text("Masukkan Nama: ")

    print("Pilih Jabatan:")
    for idx, pos in enumerate(positions, start=1):
        print(f"{idx}. {pos[0]} (Gaji Pokok: {format_rupiah(pos[1])})")
    pos_choice = get_valid_int(f"Pilihan (1-{len(positions)}): ", 1, len(positions))

    employees.append([emp_id, name, pos_choice - 1, 0, 0, 0])
    save_employees(DATA_FILE, employees)
    print(f"Karyawan {name} ({emp_id}) berhasil ditambahkan.")


def update_attendance(employees):
    """Update monthly attendance, late count, and overtime hours for an employee."""
    if not employees:
        print("\nData karyawan masih kosong.")
        return

    print("\n--- Input / Ubah Presensi ---")
    emp_id = input("Masukkan ID Karyawan: ").strip()
    index = find_employee_index(employees, emp_id)
    if index == -1:
        print(f"Karyawan dengan ID {emp_id} tidak ditemukan.")
        return

    emp = employees[index]
    print(f"Karyawan: {emp[1]} ({emp[0]} - {positions[emp[2]][0]})")

    days_present = get_valid_int(f"Jumlah hadir (0-{WORKING_DAYS}): ", 0, WORKING_DAYS)
    late_count = get_valid_int(f"Jumlah terlambat (0-{days_present}): ", 0, days_present)
    overtime_hours = get_valid_int("Jam lembur (0-60): ", 0, 60)

    emp[3] = days_present
    emp[4] = late_count
    emp[5] = overtime_hours
    save_employees(DATA_FILE, employees)
    print(f"Presensi {emp[1]} ({emp[0]}) berhasil diperbarui.")


def print_payslip(employees, payslips):
    """Print detailed payslip for an employee and update the payslips list."""
    if not employees:
        print("\nData karyawan masih kosong.")
        return

    print("\n--- Cetak Slip Gaji ---")
    emp_id = input("Masukkan ID Karyawan: ").strip()
    index = find_employee_index(employees, emp_id)
    if index == -1:
        print(f"Karyawan dengan ID {emp_id} tidak ditemukan.")
        return

    emp = employees[index]
    calc = calculate_salary(emp)
    update_payslip_record(payslips, emp[0], calc["gross"], calc["deductions"], calc["net_salary"])

    print("\n" + "=" * 52)
    print(f"SLIP GAJI: {emp[1]} ({emp[0]}) - {calc['position_name']}")
    print("=" * 52)
    print(f"{'Gaji pokok':<34} {format_rupiah(calc['base_salary']):>16}")
    print(
        f"{'Potongan tidak hadir (' + str(calc['absent_days']) + ' hr)':<34} "
        f"{'-' + format_rupiah(calc['absent_deduction']):>16}"
    )
    print(
        f"{'Tunjangan jabatan (' + str(calc['allowance_pct']) + '%)':<34} "
        f"{'+' + format_rupiah(calc['allowance']):>16}"
    )
    print(
        f"{'Transport (' + str(emp[3]) + ' hr)':<34} "
        f"{'+' + format_rupiah(calc['transport']):>16}"
    )

    if calc["position_name"] == "Manager":
        overtime_label = "Lembur (Manager tdk dpt lembur)"
    elif calc["overtime_hours"] > MAX_OVERTIME_HOURS:
        overtime_label = f"Lembur ({calc['overtime_hours']} jam, dibayar {calc['paid_overtime']})"
    else:
        overtime_label = f"Lembur ({calc['overtime_hours']} jam)"
    print(f"{overtime_label:<34} {'+' + format_rupiah(calc['overtime_pay']):>16}")

    if calc["has_bonus"]:
        print(f"{'Bonus kehadiran':<34} {'+' + format_rupiah(calc['bonus']):>16}")

    print(
        f"{'Potongan terlambat (' + str(calc['late_count']) + 'x)':<34} "
        f"{'-' + format_rupiah(calc['late_deduction']):>16}"
    )
    print(f"{'BPJS (2%)':<34} {'-' + format_rupiah(calc['bpjs']):>16}")
    print("-" * 52)
    print(f"{'GAJI BERSIH':<34} {format_rupiah(calc['net_salary']):>16}")
    if calc["has_sp1"]:
        print("Catatan: SP1")
    print("=" * 52)


def show_payroll_recap(employees):
    """Display payroll recap table, totals, average, highest earner, SP1, and bonus lists."""
    print("\n--- Rekap Penggajian ---")
    if not employees:
        print("Data karyawan masih kosong. Rekap tidak dapat dihitung.")
        return

    print("-" * 54)
    print(f"{'ID':<6} {'Nama':<14} {'Jabatan':<12} {'Gaji Bersih':>18}")
    print("-" * 54)

    total_salary = 0
    highest_salary = -1
    highest_name = ""
    sp1_names = []
    bonus_names = []

    for emp in employees:
        calc = calculate_salary(emp)
        net_salary = calc["net_salary"]
        total_salary += net_salary

        if net_salary > highest_salary:
            highest_salary = net_salary
            highest_name = emp[1]

        if calc["has_sp1"]:
            sp1_names.append(emp[1])
        if calc["has_bonus"]:
            bonus_names.append(emp[1])

        print(f"{emp[0]:<6} {emp[1]:<14} {calc['position_name']:<12} {format_rupiah(net_salary):>18}")

    print("-" * 54)
    average_salary = round(total_salary / len(employees))
    sp1_text = ", ".join(sp1_names) if sp1_names else "-"
    bonus_text = ", ".join(bonus_names) if bonus_names else "-"

    print(f"Total gaji  : {format_rupiah(total_salary)}")
    print(f"Rata-rata   : {format_rupiah(average_salary)}")
    print(f"Tertinggi   : {highest_name} ({format_rupiah(highest_salary)})")
    print(f"SP1         : {sp1_text}")
    print(f"Bonus hadir : {bonus_text}")


def search_employees(employees):
    """Bonus feature: search employees by ID or partial name (case-insensitive)."""
    if not employees:
        print("\nData karyawan masih kosong.")
        return

    print("\n--- Cari Karyawan ---")
    keyword = get_non_empty_text("Masukkan ID atau kata kunci nama: ").lower()
    matches = []
    for emp in employees:
        if keyword in emp[0].lower() or keyword in emp[1].lower():
            matches.append(emp)

    if not matches:
        print("Karyawan tidak ditemukan.")
        return

    print("-" * 68)
    print(f"{'ID':<6} {'Nama':<14} {'Jabatan':<12} {'Hadir':>6} {'Gaji Bersih':>18}")
    print("-" * 68)
    for emp in matches:
        calc = calculate_salary(emp)
        print(
            f"{emp[0]:<6} {emp[1]:<14} {calc['position_name']:<12} "
            f"{emp[3]:>6} {format_rupiah(calc['net_salary']):>18}"
        )
    print("-" * 68)


# === 6. PROGRAM UTAMA ===
def main():
    """Main program loop."""
    employees = load_employees(DATA_FILE)
    payslips = []

    while True:
        show_menu()
        choice = get_valid_int("Pilih menu (0-6): ", 0, 6)

        if choice == 1:
            display_employees(employees)
        elif choice == 2:
            add_employee(employees)
        elif choice == 3:
            update_attendance(employees)
        elif choice == 4:
            print_payslip(employees, payslips)
        elif choice == 5:
            show_payroll_recap(employees)
        elif choice == 6:
            search_employees(employees)
        elif choice == 0:
            save_employees(DATA_FILE, employees)
            print("Data disimpan. Terima kasih telah menggunakan program!")
            break


main()
