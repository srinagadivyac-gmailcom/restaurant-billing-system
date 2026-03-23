from db_details import connect_database
import csv
from datetime import datetime

def money(x):
    return f"{x:.2f}/-"

def safe_str_input(prompt):
    return input(prompt).strip().lower()

# LOGGING FUNCTION
def log_change(manager_id=None, admin_id=None, staff_id=None, action=None, table_name=None, record_id=None):
    conn=connect_database()
    cur=conn.cursor()
    cur.execute("""
        INSERT INTO change_logs (manager_id, admin_id, staff_id, action, table_name, record_id)
        VALUES (%s,%s,%s,%s,%s,%s)""", (manager_id, admin_id, staff_id, action, table_name, record_id))
    conn.commit()
    conn.close()

# ID GENERATORS
def generate_admin_id():
    conn=connect_database()
    cur=conn.cursor()
    cur.execute("SELECT admin_id FROM admin ORDER BY admin_id DESC LIMIT 1")
    res=cur.fetchone()
    conn.close()
    return "Hydadmin001" if not res else f"Hydadmin{int(res[0][8:])+1:03d}"

def generate_staff_id():
    conn=connect_database()
    cur=conn.cursor()
    cur.execute("SELECT staff_id FROM staff ORDER BY staff_id DESC LIMIT 1")
    res=cur.fetchone()
    conn.close()
    return "Hyd0001" if not res else f"Hyd{int(res[0][3:])+1:04d}"

# MANAGER / ADMIN / STAFF MANAGEMENT
def add_admin(manager_id):
    name = input("Admin Name: ")
    username = input("Username: ")
    password = input("Password: ")
    aid = generate_admin_id()
    conn = connect_database(); cur = conn.cursor()
    cur.execute("INSERT INTO admin (admin_id,name,username,password) VALUES (%s,%s,%s,%s)",
                (aid,name,username,password))
    conn.commit(); conn.close()
    print(f"Admin added: {name}")
    log_change(manager_id=manager_id, action=f"Added admin {name}", table_name="admin", record_id=aid)

def add_staff(actor_id, actor_role):
    name = input("Staff Name: ")
    username = input("Username: ")
    password = input("Password: ")
    role = safe_str_input("Role (waiter/cashier): ")
    if role not in ["waiter", "cashier"]:
        print("Invalid role.")
        return
    sid = generate_staff_id()
    conn = connect_database(); cur = conn.cursor()
    cur.execute("INSERT INTO staff (staff_id,name,username,password,role,status) VALUES (%s,%s,%s,%s,%s,%s)",
                (sid,name,username,password,role,'active'))
    conn.commit(); conn.close()
    print(f"Added {role}: {name}")
    if actor_role == 'manager':
        log_change(manager_id=actor_id, action=f"Added staff {name}", table_name="staff", record_id=sid)
    else:
        log_change(admin_id=actor_id, action=f"Added staff {name}", table_name="staff", record_id=sid)

def view_admins():
    conn = connect_database()
    cur = conn.cursor()
    cur.execute("SELECT admin_id, name, username FROM admin")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No admins found.")
        return
    print("\n-----------ADMIN LIST------------")
    for r in rows:
        print(f"{r[0]} | {r[1]} | {r[2]}")

def view_staff():
    conn = connect_database()
    cur = conn.cursor()
    cur.execute("SELECT staff_id,name,role,status FROM staff")
    rows = cur.fetchall()
    conn.close()
    print("\n------------STAFF LIST-----------")
    for r in rows:
        print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

def deactivate_staff(actor_id, actor_role):
    view_staff()
    sid = input("Enter Staff ID to deactivate: ").strip()
    conn = connect_database()
    cur = conn.cursor()

    #Check if staff exists
    cur.execute("SELECT name, status FROM staff WHERE staff_id=%s", (sid,))
    staff = cur.fetchone()

    if not staff:
        print("Staff ID not found.")
        conn.close()
        return

    if staff[1] == 'inactive':
        print(f"Staff '{staff[0]}' is already inactive.")
        conn.close()
        return

    #Proceed to deactivate
    cur.execute("UPDATE staff SET status='inactive' WHERE staff_id=%s", (sid,))
    conn.commit()
    conn.close()

    print(f"Staff '{staff[0]}' deactivated successfully.")
    if actor_role == 'manager':
        log_change(manager_id=actor_id, action=f"Deactivated staff {sid}", table_name="staff", record_id=sid)
    else:
        log_change(admin_id=actor_id, action=f"Deactivated staff {sid}", table_name="staff", record_id=sid)

def reactivate_staff(actor_id, actor_role):
    conn = connect_database()
    cur = conn.cursor()

    cur.execute("SELECT staff_id, name FROM staff WHERE status='inactive'")
    rows = cur.fetchall()

    if not rows:
        print("No inactive staff.")
        conn.close()
        return

    print("\n----------INACTIVE STAFF---------")
    for r in rows:
        print(f"{r[0]} | {r[1]}")

    sid = input("Enter Staff ID to reactivate: ").strip()

    #Check if staff exists and is inactive
    cur.execute("SELECT name, status FROM staff WHERE staff_id=%s", (sid,))
    staff = cur.fetchone()

    if not staff:
        print("Staff ID not found.")
        conn.close()
        return

    if staff[1] == 'active':
        print(f"Staff '{staff[0]}' is already active.")
        conn.close()
        return

    #To reactivate
    cur.execute("UPDATE staff SET status='active' WHERE staff_id=%s", (sid,))
    conn.commit()
    conn.close()

    print(f"Staff '{staff[0]}' reactivated successfully.")
    if actor_role == 'manager':
        log_change(manager_id=actor_id, action=f"Reactivated staff {sid}", table_name="staff", record_id=sid)
    else:
        log_change(admin_id=actor_id, action=f"Reactivated staff {sid}", table_name="staff", record_id=sid)

def view_audit_trail():
    conn=connect_database()
    cur=conn.cursor()

    print("\n-------AUDIT TRAIL FILTER---------")
    print("\n1.All Logs")
    print("\n2.Only Manager Actions")
    print("\n3.Only Admin Actions")
    print("\n4.Only Staff Actions")
    choice=input("Select filter (1-4): ").strip()

    role_filter=None
    if choice=='2':
        role_filter='manager'
    elif choice=='3':
        role_filter='admin'
    elif choice=='4':
        role_filter='staff'

    # Optional date filter
    use_date_filter=input("Filter by date range? (yes/no): ").strip().lower()
    date_from=date_to=None
    if use_date_filter=='yes':
        date_from=input("From date (YYYY-MM-DD): ").strip()
        date_to=input("To date (YYYY-MM-DD): ").strip()

    where_clauses=[]
    params=[]

    if role_filter=='manager':
        where_clauses.append("c.manager_id IS NOT NULL")
    elif role_filter=='admin':
        where_clauses.append("c.admin_id IS NOT NULL")
    elif role_filter=='staff':
        where_clauses.append("c.staff_id IS NOT NULL")

    if date_from and date_to:
        where_clauses.append("DATE(c.changed_at) BETWEEN %s AND %s")
        params.extend([date_from,date_to])

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    query = f"""
            SELECT 
            COALESCE(m.manager_id, a.admin_id, s.staff_id, 'N/A') AS user_id,
            COALESCE(m.name, a.name, s.name, 'Unknown') AS user_name,
            CASE
            WHEN m.manager_id IS NOT NULL THEN 'Manager'
            WHEN a.admin_id IS NOT NULL THEN 'Admin'
            WHEN s.staff_id IS NOT NULL THEN 'Staff'
            ELSE 'Unknown'
            END AS role,
            c.table_name, c.record_id, c.action, c.changed_at 
            FROM change_logs c 
            LEFT JOIN manager m ON c.manager_id = m.manager_id 
            LEFT JOIN admin a ON c.admin_id = a.admin_id
            LEFT JOIN staff s ON c.staff_id = s.staff_id
            {where_sql} ORDER BY c.changed_at DESC LIMIT 200
            """

    cur.execute(query, params)
    rows=cur.fetchall()
    conn.close()

    if not rows:
        print("\nNo audit logs found for the selected filter.")
        return

    print("\n-------------AUDIT TRAIL--------------")
    print("Timestamp | User (ID) | Role | Table | Record | Action")
    print("-" * 100)
    for user_id, user_name, role, table, record, action, ts in rows:
        print(f"[{ts}] {user_name} ({user_id}) | {role} | {table} | {record} | {action}")

# MENU MANAGEMENT
def view_menu(show_inactive=True):
    conn=connect_database()
    cur=conn.cursor()
    query="SELECT item_id,name,category,price,gst_percent,stock,available FROM menu"
    if not show_inactive:
        query+=" WHERE available='yes'"
    cur.execute(query)
    rows=cur.fetchall()
    conn.close()
    print("\n-------------MENU-------------")
    for r in rows:
        warn = "LOW STOCK" if r[5] <= 10 else ""
        print(f"{r[0]} | {r[1]} | {r[2]} | {money(r[3])} | GST {r[4]}% | Stock {r[5]} | {r[6]} {warn}")

def add_menu_item(actor_id,actor_role):
    try:
        name=input("Item Name: ")
        category=input("Category: ")
        price=float(input("Price: "))
        gst=float(input("GST %: "))
        stock=int(input("Stock: "))
    except ValueError:
        print("Invalid input.")
        return
    avail='yes' if stock>0 else 'no'
    conn=connect_database(); cur = conn.cursor()
    cur.execute("INSERT INTO menu (name,category,price,gst_percent,stock,available) VALUES (%s,%s,%s,%s,%s,%s)",
                (name,category,price,gst,stock,avail))
    conn.commit()
    conn.close()
    print("Menu item added.")
    if actor_role=='manager':
        log_change(manager_id=actor_id, action=f"Added menu item {name}", table_name="menu")
    else:
        log_change(admin_id=actor_id, action=f"Added menu item {name}", table_name="menu")

def update_menu_item(actor_id,actor_role):
    view_menu()
    #Get Item ID
    try:
        iid=int(input("\nEnter Item ID to update: ").strip())
    except ValueError:
        print("Invalid input for Item ID.")
        return

    conn=connect_database()
    cur=conn.cursor()

    #Check if item exists
    cur.execute("SELECT name, price, gst_percent, stock, available FROM menu WHERE item_id=%s", (iid,))
    item=cur.fetchone()

    if not item:
        print("Item ID not found.")
        conn.close()
        return

    name, old_price, old_gst, current_stock, available = item
    print(f"\nEditing Item:  {name}")
    print(f"   Current Price: {old_price:.2f}/- | GST: {old_gst}% | Stock: {current_stock} | Available: {available}")

    #Input new values
    try:
        price_input=input(f"New Price [{old_price:.2f}/-]: ").strip()
        gst_input=input(f"New GST % [{old_gst}%]: ").strip()
        stock_input=input("Add Stock (enter 0 if no change): ").strip()

        price=float(price_input) if price_input else old_price
        gst=float(gst_input) if gst_input else old_gst
        added_stock=int(stock_input) if stock_input else 0
    except ValueError:
        print("Invalid numeric input.")
        conn.close()
        return

    new_stock=current_stock + added_stock
    avail='yes' if new_stock > 0 else 'no'

    #Check if anything actually changed
    if price==old_price and gst == old_gst and added_stock == 0:
        print("No changes detected. Nothing updated.")
        conn.close()
        return

    cur.execute("""UPDATE menu SET price=%s, gst_percent=%s, stock=%s, available=%s WHERE item_id=%s
    """, (price, gst, new_stock, avail, iid))
    conn.commit()
    conn.close()

    print(f"\n Menu item '{name}' updated successfully!")
    print(f"   Previous stock: {current_stock}, Added: {added_stock}, New stock: {new_stock}")
    print(f"   Updated Price: {price:.2f}\-, GST: {gst}%")

    if actor_role=='manager':
        log_change(manager_id=actor_id, action=f"Updated menu item {iid} (+{added_stock} stock)", table_name="menu", record_id=str(iid))
    else:
        log_change(admin_id=actor_id, action=f"Updated menu item {iid} (+{added_stock} stock)", table_name="menu", record_id=str(iid))


def deactivate_menu_item(actor_id, actor_role):
    view_menu(False)
    iid=input("Enter Item ID to deactivate: ").strip()
    conn=connect_database()
    cur=conn.cursor()

    #Check if item exists
    cur.execute("SELECT name, available FROM menu WHERE item_id=%s", (iid,))
    item=cur.fetchone()

    if not item:
        print("Item ID not found.")
        conn.close()
        return

    if item[1]=='no':
        print(f"Item '{item[0]}' is already inactive.")
        conn.close()
        return

    #Proceed to deactivate
    cur.execute("UPDATE menu SET available='no' WHERE item_id=%s", (iid,))
    conn.commit()
    conn.close()

    print(f"Item '{item[0]}' deactivated successfully.")
    if actor_role=='manager':
        log_change(manager_id=actor_id, action=f"Deactivated menu item {iid}", table_name="menu", record_id=str(iid))
    else:
        log_change(admin_id=actor_id, action=f"Deactivated menu item {iid}", table_name="menu", record_id=str(iid))

def reactivate_menu_item(actor_id, actor_role):
    conn=connect_database()
    cur=conn.cursor()

    cur.execute("SELECT item_id, name FROM menu WHERE available='no'")
    rows=cur.fetchall()

    if not rows:
        print("No inactive items.")
        conn.close()
        return

    print("\n-----------INACTIVE MENU ITEMS------------")
    for r in rows:
        print(f"{r[0]} | {r[1]}")

    iid=input("Enter Item ID to reactivate: ").strip()

    #Check if item exists
    cur.execute("SELECT name, available, stock FROM menu WHERE item_id=%s", (iid,))
    item=cur.fetchone()

    if not item:
        print("Item ID not found.")
        conn.close()
        return

    if item[1]=='yes':
        print(f"Item '{item[0]}' is already active.")
        conn.close()
        return

    #Proceed to reactivate (only if stock > 0)
    new_status='yes' if item[2] > 0 else 'no'
    cur.execute("UPDATE menu SET available=%s WHERE item_id=%s", (new_status, iid))
    conn.commit()
    conn.close()

    if new_status=='yes':
        print(f"Item '{item[0]}' reactivated successfully.")
    else:
        print(f"Item '{item[0]}' could not be reactivated (out of stock).")

    if actor_role=='manager':
        log_change(manager_id=actor_id, action=f"Reactivated menu item {iid}", table_name="menu", record_id=str(iid))
    else:
        log_change(admin_id=actor_id, action=f"Reactivated menu item {iid}", table_name="menu", record_id=str(iid))

def _parse_date_input(label, default=None):
    while True:
        raw = input(f"{label}{f' [{default}]' if default else ''}: ").strip()
        if default and raw == "":
            return default
        try:
            dt = datetime.strptime(raw, "%Y-%m-%d")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD.")

def view_discounts():
    conn = connect_database()
    cur = conn.cursor()
    cur.execute("""
        SELECT discount_id, name, percent, valid_from, valid_to, active
        FROM discounts ORDER BY active DESC, percent DESC, valid_from DESC""")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("\nNo discounts found.")
        return
    print("\n------------DISCOUNTS-----------")
    print("ID | Name | % | Valid From | Valid To | Active")
    print("-" * 70)
    for d_id, name, pct, vfrom, vto, active in rows:
        print(f"{d_id} | {name} | {pct}% | {vfrom} | {vto} | {active}")

def add_discount(manager_id):
    print("\n------ADD DISCOUNT--------")
    name = input("Discount Name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    try:
        percent = float(input("Percent (e.g., 10 for 10%): ").strip())
        if percent <= 0 or percent > 100:
            print("Percent must be between 0 and 100.")
            return
    except ValueError:
        print("Invalid percent.")
        return

    valid_from = _parse_date_input("Valid From (YYYY-MM-DD)")
    valid_to = _parse_date_input("Valid To (YYYY-MM-DD)")

    if datetime.strptime(valid_to, "%Y-%m-%d") < datetime.strptime(valid_from, "%Y-%m-%d"):
        print("Valid To cannot be earlier than Valid From.")
        return

    conn = connect_database()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO discounts (name, percent, valid_from, valid_to, active) VALUES (%s,%s,%s,%s,'yes')
    """, (name, percent, valid_from, valid_to))
    conn.commit()
    conn.close()
    print(f"Discount '{name}' ({percent}%) added and activated.")
    log_change(manager_id=manager_id, action=f"Added discount '{name}'", table_name="discounts")

def update_discount(manager_id):
    print("\n--------UPDATE DISCOUNT---------")
    view_discounts()
    try:
        d_id = int(input("\nEnter Discount ID to update: ").strip())
    except ValueError:
        print("Invalid Discount ID.")
        return
    conn = connect_database()
    cur = conn.cursor()
    cur.execute("SELECT name, percent, valid_from, valid_to FROM discounts WHERE discount_id=%s", (d_id,))
    row = cur.fetchone()
    if not row:
        print("Discount not found.")
        conn.close()
        return
    old_name, old_percent, old_from, old_to = row
    print(f"\nEditing: {old_name} | {old_percent}% | {old_from} → {old_to}")
    name = input(f"New Name [{old_name}]: ").strip() or old_name
    try:
        p_in = input(f"New Percent [{old_percent}%]: ").strip()
        percent = float(p_in) if p_in else float(old_percent)
        if percent <= 0 or percent > 100:
            print("Percent must be between 0 and 100.")
            conn.close()
            return
    except ValueError:
        print("Invalid percent.")
        conn.close()
        return
    valid_from = _parse_date_input("New Valid From (YYYY-MM-DD)", default=old_from)
    valid_to = _parse_date_input("New Valid To (YYYY-MM-DD)", default=old_to)

    if datetime.strptime(valid_to, "%Y-%m-%d") < datetime.strptime(valid_from, "%Y-%m-%d"):
        print("Valid To cannot be earlier than Valid From.")
        conn.close()
        return
    cur.execute("""
        UPDATE discounts SET name=%s, percent=%s, valid_from=%s, valid_to=%s WHERE discount_id=%s
    """, (name, percent, valid_from, valid_to, d_id))
    conn.commit()
    conn.close()

    print("Discount updated successfully.")
    log_change(manager_id=manager_id, action=f"Updated discount {d_id}", table_name="discounts", record_id=str(d_id))

def toggle_discount_status(manager_id):
    print("\n-------TOGGLE DISCOUNT STATUS (ON/OFF)------")
    view_discounts()
    try:
        d_id = int(input("\nEnter Discount ID to toggle: ").strip())
    except ValueError:
        print("Invalid Discount ID.")
        return

    conn = connect_database()
    cur = conn.cursor()

    cur.execute("SELECT active FROM discounts WHERE discount_id=%s", (d_id,))
    row = cur.fetchone()
    if not row:
        print("Discount not found.")
        conn.close()
        return

    current_status = row[0]
    new_status = 'no' if current_status == 'yes' else 'yes'

    cur.execute("UPDATE discounts SET active=%s WHERE discount_id=%s", (new_status, d_id))
    conn.commit()
    conn.close()

    print(f"Discount {d_id} is now {'ACTIVE' if new_status == 'yes' else 'INACTIVE'}.")
    log_change(manager_id=manager_id, action=f"Toggled discount {d_id} to {new_status}", table_name="discounts", record_id=str(d_id))

# ORDER MANAGEMENT
def view_open_orders():
    conn=connect_database()
    cur=conn.cursor()
    cur.execute("SELECT order_id,table_no,customer_name,total,staff_id FROM orders WHERE status='open'")
    rows=cur.fetchall(); conn.close()
    if not rows:
        print("No open orders.")
        return False
    print("\n----------OPEN ORDERS---------")
    for r in rows:
        print(f"OrderID:{r[0]} | Table:{r[1]} | Customer:{r[2]} | {money(r[3])} | Staff:{r[4]}")
    return True

def take_order(staff_id):
    conn=connect_database()
    cur=conn.cursor()

    print("\n---------TAKIN NEW ORDER------------")

    #Getting valid table number
    while True:
        try:
            table=int(input("Enter Table Number: ").strip())
            if table<=0:
                print("Table number must be a positive integer.")
                continue
        except ValueError:
            print("Invalid input. Please enter a valid table number.")
            continue

        #Check if the table is already occupied
        cur.execute("SELECT COUNT(*) FROM orders WHERE table_no=%s AND status='open'", (table,))
        if cur.fetchone()[0]>0:
            print(f"Table {table} already has an open order. Choose another table.")
        else:
            break

    #Getting customer name
    cname=input("Customer Name: ").strip()
    if not cname:
        print("Customer name cannot be empty.")
        conn.close()
        return

    #Get customer mobile (mandatory, numeric and length check)
    while True:
        cmob=input("Customer Mobile: ").strip()
        if not cmob:
            print("Mobile number is mandatory.")
            continue
        if not cmob.isdigit():
            print("Mobile number must contain only digits.")
            continue
        if len(cmob)!=10:
            print("Mobile number must be 10 digits")
            continue
        break

    #Creating new order
    cur.execute("""
        INSERT INTO orders (table_no, staff_id, customer_name, customer_mobile) 
        VALUES (%s, %s, %s, %s)""", (table, staff_id, cname, cmob))
    conn.commit()
    cur.execute("SELECT LAST_INSERT_ID()")
    oid=cur.fetchone()[0]

    added_items=set()
    print(f"\nNew Order Created (Order ID: {oid}) for Table {table}")

    #Addding items into the orders
    while True:
        view_menu(False)
        try:
            item=int(input("\nEnter Item ID (0 to finish): ").strip())
        except ValueError:
            print("Please enter a valid Item ID number.")
            continue

        if item==0:
            break

        #Validate item availableor not
        cur.execute("SELECT name, stock, price FROM menu WHERE item_id=%s AND available='yes'", (item,))
        row=cur.fetchone()
        if not row:
            print("Invalid or unavailable item.")
            continue

        item_name,stock,price=row

        try:
            qty=int(input(f"Quantity for '{item_name}' (Stock: {stock}): ").strip())
            if qty<=0:
                print("Quantity must be greater than 0.")
                continue
        except ValueError:
            print("Invalid quantity. Please enter a number.")
            continue

        if qty>stock:
            print(f"Only {stock} of '{item_name}' available. Please enter a smaller quantity.")
            continue

        #Add/update order item
        if item in added_items:
            cur.execute("""
            UPDATE order_items SET quantity = quantity + %s WHERE order_id = %s AND item_id = %s
            """, (qty, oid, item))
        else:
            cur.execute("""
            INSERT INTO order_items (order_id, item_id, quantity, price) VALUES (%s, %s, %s, %s)
            """, (oid, item, qty, price))
            added_items.add(item)

        #Update stock
        cur.execute("""
            UPDATE menu SET stock = stock - %s, available = IF(stock - %s <= 0, 'no', 'yes') 
            WHERE item_id = %s""", (qty, qty, item))
        conn.commit()

        print(f"Added {qty} * '{item_name}' ({price:.2f}/- each)")

    #Cancel empty order if no items
    cur.execute("SELECT COUNT(*) FROM order_items WHERE order_id=%s", (oid,))
    if cur.fetchone()[0]==0:
        cur.execute("DELETE FROM orders WHERE order_id=%s",(oid,))
        conn.commit()
        conn.close()
        print("Order cancelled — no items added.")
        return

    #Calculate totals
    cur.execute("""
        SELECT SUM(oi.price * oi.quantity), SUM(oi.price * oi.quantity * m.gst_percent / 100)
        FROM order_items oi JOIN menu m ON oi.item_id = m.item_id WHERE oi.order_id = %s
    """, (oid,))
    subtotal,gst=cur.fetchone()
    subtotal,gst=round(subtotal or 0, 2), round(gst or 0, 2)
    total=round(subtotal+gst,2)

    #Update totals
    cur.execute("""UPDATE orders SET subtotal = %s, gst = %s, total = %s WHERE order_id = %s
    """, (subtotal, gst, total, oid))
    conn.commit()
    conn.close()

    print(f"\nOrder {oid} created successfully!")
    print(f"   Customer: {cname} | Mobile: {cmob}")
    print(f"   Subtotal: {subtotal:.2f}/- | GST: {gst:.2f}/- | Total: {total:.2f}/-")

    log_change(staff_id=staff_id, action=f"Created order {oid}", table_name="orders", record_id=str(oid))

def modify_order(staff_id):
    if not view_open_orders():
        return
    conn=connect_database()
    cur=conn.cursor()
    try:
        oid=int(input("\nEnter Order ID to modify: ").strip())
    except ValueError:
        print("Invalid input for Order ID.")
        conn.close()
        return

    cur.execute("SELECT status FROM orders WHERE order_id=%s AND staff_id=%s", (oid, staff_id))
    res=cur.fetchone()
    if not res:
        print("Order not found or not assigned to you.")
        conn.close()
        return
    if res[0]=='closed':
        print("Order already closed. Cannot modify.")
        conn.close()
        return
    print(f"\nEditing Order #{oid} — Use the options below to modify it:")

    while True:
        print("\n1.Add Item")
        print("\n2.Remove Item")
        print("\n3.Change Item Quantity")
        print("\n4.View Current Items")
        print("\n5.Done")
        ch=input("Choice: ").strip()
        if ch=='1':
            view_menu(False)
            try:
                item_id=int(input("Enter Item ID to add: ").strip())
            except ValueError:
                print("Invalid input for Item ID.")
                continue

            cur.execute("SELECT name, stock, price FROM menu WHERE item_id=%s AND available='yes'", (item_id,))
            item=cur.fetchone()
            if not item:
                print("Invalid or unavailable item.")
                continue

            item_name,stock,price=item
            if stock<=0:
                print(f"'{item_name}' is out of stock.")
                continue

            try:
                qty=int(input(f"Quantity for '{item_name}' (Stock: {stock}): ").strip())
                if qty<=0:
                    print("Quantity must be greater than 0.")
                    continue
            except ValueError:
                print("Invalid quantity.")
                continue

            if qty>stock:
                print(f"Only {stock} left in stock. Please reduce quantity.")
                continue

            # Insert or update item in order_items
            cur.execute("SELECT quantity FROM order_items WHERE order_id=%s AND item_id=%s", (oid, item_id))
            exists=cur.fetchone()
            if exists:
                cur.execute("""
                UPDATE order_items SET quantity = quantity + %s WHERE order_id=%s AND item_id=%s
                """, (qty, oid, item_id))
            else:
                cur.execute("""
                INSERT INTO order_items (order_id, item_id, quantity, price) VALUES (%s, %s, %s, %s)
                """, (oid, item_id, qty, price))

            # Deduct stock
            cur.execute("""
                UPDATE menu SET stock = stock - %s, available = IF(stock - %s <= 0, 'no', 'yes')
                WHERE item_id = %s""", (qty, qty, item_id))
            conn.commit()
            print(f"Added {qty} * '{item_name}' to order.")

        elif ch=='2':
            try:
                item_id=int(input("Enter Item ID to remove: ").strip())
            except ValueError:
                print("Invalid input for Item ID.")
                continue

            cur.execute("SELECT quantity FROM order_items WHERE order_id=%s AND item_id=%s", (oid, item_id))
            existing=cur.fetchone()
            if not existing:
                print("This item is not part of the order.")
                continue

            qty=existing[0]

            # Remove from order and restore stock
            cur.execute("DELETE FROM order_items WHERE order_id=%s AND item_id=%s", (oid, item_id))
            cur.execute("""
            UPDATE menu SET stock = stock + %s, available = IF(stock + %s > 0, 'yes', 'no')
            WHERE item_id = %s""", (qty, qty, item_id))
            conn.commit()
            print(f"Removed Item ID {item_id} from order.")

        elif ch=='3':
            try:
                item_id=int(input("Enter Item ID to modify quantity: ").strip())
            except ValueError:
                print("Invalid Item ID.")
                continue

            cur.execute("SELECT quantity FROM order_items WHERE order_id=%s AND item_id=%s", (oid, item_id))
            existing=cur.fetchone()
            if not existing:
                print("This item is not part of the order.")
                continue

            old_qty=existing[0]
            print(f"Current quantity: {old_qty}")

            try:
                new_qty=int(input("Enter new quantity: ").strip())
                if new_qty<=0:
                    print("Quantity must be greater than 0.")
                    continue
            except ValueError:
                print("Invalid input for quantity.")
                continue

            diff=new_qty-old_qty
            # If increasing quantity, check stock
            if diff>0:
                cur.execute("SELECT stock FROM menu WHERE item_id=%s",(item_id,))
                stock=cur.fetchone()[0]
                if diff>stock:
                    print(f"Not enough stock. Only {stock} left.")
                    continue

            # Apply update
            cur.execute("""
            UPDATE order_items SET quantity=%s WHERE order_id=%s AND item_id=%s
            """, (new_qty, oid, item_id))
            cur.execute("""
            UPDATE menu SET stock = stock - %s, available = IF(stock - %s <= 0, 'no', 'yes')
            WHERE item_id=%s""", (diff, diff, item_id))
            conn.commit()
            print(f"Updated Item ID {item_id}: quantity changed from {old_qty} → {new_qty}.")

        elif ch=='4':
            cur.execute("""
            SELECT m.name, oi.quantity, oi.price, (oi.quantity * oi.price) AS total
            FROM order_items oi JOIN menu m ON oi.item_id = m.item_id WHERE oi.order_id = %s""", (oid,))
            rows = cur.fetchall()
            if not rows:
                print("No items in this order yet.")
            else:
                print("\n-----------CURRENT ORDER ITEMS -----------")
                print("Item Name | Quantity | Price | Total")
                print("-" * 50)
                for r in rows:
                    print(f"{r[0]} | {r[1]} | ₹{r[2]:.2f} | ₹{r[3]:.2f}")

        elif ch=='0':
            break
        else:
            print("Invalid choice. Please select a valid option.")

    #Recalculate order totals after modifications
    cur.execute("""
    SELECT SUM(oi.price * oi.quantity), SUM(oi.price * oi.quantity * m.gst_percent / 100)
    FROM order_items oi JOIN menu m ON oi.item_id = m.item_id WHERE oi.order_id = %s""", (oid,))
    subtotal,gst=cur.fetchone()
    subtotal,gst=round(subtotal or 0, 2), round(gst or 0, 2)
    total=round(subtotal + gst, 2)

    cur.execute("""
    UPDATE orders SET subtotal=%s, gst=%s, total=%s WHERE order_id=%s""", (subtotal, gst, total, oid))
    conn.commit()
    conn.close()

    print(f"\nOrder {oid} updated successfully.")
    print(f"   Subtotal: {subtotal:.2f}/- | GST: {gst:.2f}/- | Total: {total:.2f}/-")

    log_change(staff_id=staff_id, action=f"Modified order {oid}", table_name="orders", record_id=str(oid))

def close_order(user_role, staff_id=None):
    if not view_open_orders():
        return
    conn = connect_database()
    cur = conn.cursor()
    try:
        oid=int(input("\nEnter Order ID to close: ").strip())
    except ValueError:
        print("Invalid input for Order ID.")
        conn.close()
        return

    # Verify order validity and ownership (if waiter)
    if user_role=='waiter':
        cur.execute("SELECT status FROM orders WHERE order_id=%s AND staff_id=%s", (oid, staff_id))
    else:
        cur.execute("SELECT status FROM orders WHERE order_id=%s", (oid,))
    result=cur.fetchone()

    if not result:
        print("Order not found or access denied.")
        conn.close()
        return

    status=result[0]

    if status=='closed':
        print("Order already closed.")
        conn.close()
        return

    # Always recalculate live totals
    cur.execute("""
    SELECT SUM(oi.price * oi.quantity), SUM(oi.price * oi.quantity * m.gst_percent / 100)
    FROM order_items oi JOIN menu m ON oi.item_id = m.item_id WHERE oi.order_id = %s""", (oid,))
    subtotal,gst=cur.fetchone()
    subtotal,gst=round(subtotal or 0, 2), round(gst or 0, 2)
    total=round(subtotal + gst, 2)

    # Fetch customer details
    cur.execute("SELECT customer_name, customer_mobile FROM orders WHERE order_id=%s",(oid,))
    customer=cur.fetchone()
    cname,mobile=customer if customer else ("Guest", None)

    # Loyalty discount eligibility
    cur.execute("SELECT COUNT(*) FROM orders WHERE customer_mobile=%s AND status='closed'",(mobile,))
    past_visits=cur.fetchone()[0]
    loyalty_discount=20 if past_visits >= 5 else 0

    # Active discount
    cur.execute("""
    SELECT name, percent FROM discounts WHERE active='yes' AND CURDATE() BETWEEN valid_from AND valid_to
    ORDER BY percent DESC LIMIT 1""")
    discount=cur.fetchone()
    active_name,active_per=(discount if discount else (None, 0))

    if active_per>=loyalty_discount:
        discount_name,discount_per=active_name, active_per
    else:
        discount_name,discount_per="Loyalty Discount",loyalty_discount

    # Fetch table and customer again for preview
    cur.execute("SELECT table_no, customer_name, customer_mobile FROM orders WHERE order_id=%s", (oid,))
    table_no,cname,mobile=cur.fetchone()

    discount_amt=0
    print(f"\n--------BILL PREVIEW----------")
    print(f"Order ID: {oid} | Table: {table_no}")
    print(f"Customer: {cname} | Mobile: {mobile}")
    print("-" * 50)
    print(f"Subtotal: {subtotal:.2f}/-")
    print(f"GST: {gst:.2f}/-")
    print(f"Total (before discount): {total:.2f}/-")

    if discount_per>0:
        print(f"Eligible Discount: {discount_name} ({discount_per}%)")
        discount_amt=round(total * (discount_per / 100), 2)
        print(f"Discount Amount: {discount_amt:.2f}/-")
        print(f"Net Payable (after discount): {total - discount_amt:.2f}/-")
    else:
        print("No active discounts.")

    print("-" * 50)

    # Confirm preview
    if safe_str_input("Proceed to payment? (yes/no): ") != "yes":
        print("Order remains open. You can modify it further before closing.")
        conn.close()
        return

    total-=discount_amt

    # Confirm payment
    print(f"\nFinal Bill for Order {oid}: {total:.2f}/-")
    if safe_str_input("Confirm payment and close order? (yes/no): ") != "yes":
        print("Payment cancelled. Order not closed.")
        conn.close()
        return

    # Payment method input
    while True:
        method=safe_str_input("Payment Method (cash/card/upi): ")
        if method in ("cash","card","upi"):
            break
        print("Invalid method. Choose from cash, card, or upi.")

    # Update order record
    cur.execute("""UPDATE orders SET subtotal=%s, gst=%s, discount=%s, total=%s,
    payment_method=%s, status='closed' WHERE order_id=%s""",(subtotal,gst,discount_amt,total,method,oid))
    conn.commit()
    conn.close()

    print(f"\nOrder {oid} closed successfully!")
    print(f"   Payment Method: {method.upper()} | Amount Paid: {total:.2f}/-")

    # Log action
    if staff_id:
        log_change(staff_id=staff_id, action=f"Closed order {oid}", table_name="orders", record_id=str(oid))
    else:
        log_change(admin_id=staff_id, action=f"Closed order {oid}", table_name="orders", record_id=str(oid))

# EXPORT & REPORT
def export_billing_csv(role, staff_id=None):
    conn=connect_database()
    cur=conn.cursor()
    if role=='waiter':
        cur.execute("""SELECT order_id,table_no,customer_name,customer_mobile,subtotal,gst,discount,total,payment_method,created_at
                       FROM orders WHERE status='closed' AND staff_id=%s""",(staff_id,))
    else:
        cur.execute("""SELECT order_id,table_no,customer_name,customer_mobile,subtotal,gst,discount,total,payment_method,created_at
                       FROM orders WHERE status='closed'""")
    rows=cur.fetchall()
    conn.close()
    if not rows:
        print("No bills to export.")
        return
    filename=f"bills_{role}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow(["OrderID","Table","Customer","Mobile","Subtotal","GST","Discount","Total","Payment","Timestamp"])
        w.writerows(rows)
    print(f"Exported to {filename}")

def revenue_report(role='manager'):
    conn=connect_database()
    cur=conn.cursor()
    while True:
        print("\n-----------REVENUE REPORT MENU-----------")
        if role=='manager':
            print("1. Top 10 Most Ordered Dishes")
            print("2. Category-wise Sales Breakdown")
            print("3. Daily Total Sales Report")
            print("4. Monthly Revenue Summary")
            print("5. Average Bill Value per Customer/Table")
            print("6. Peak Hour Sales Analysis")
            print("7. Staff-wise Sales Performance")
            print("8. Total GST Collected (Daily/Monthly)")
            print("9. Coupons/Discount Impact on Revenue")
            print("0. Back")

        elif role=='admin':
            print("1. Top 10 Most Ordered Dishes")
            print("2. Category-wise Sales Breakdown")
            print("3. Daily Total Sales Report")
            print("0. Back")

        choice=input("Select report: ").strip()

        # Manager/Shared Reports
        if choice=='1':
            cur.execute("""
                SELECT m.name AS Item, SUM(oi.quantity) AS Total_Qty, 
                SUM(oi.price * oi.quantity) AS Revenue
                FROM order_items oi
                JOIN menu m ON oi.item_id = m.item_id
                JOIN orders o ON o.order_id = oi.order_id
                WHERE o.status = 'closed' GROUP BY m.name ORDER BY Total_Qty DESC LIMIT 10
            """)
            title="TOP 10 MOST ORDERED DISHES"

        elif choice=='2':
            cur.execute("""
                SELECT m.category, 
                SUM(oi.quantity) AS Total_Items_Sold, SUM(oi.price * oi.quantity) AS Total_Revenue
                FROM order_items oi
                JOIN menu m ON oi.item_id = m.item_id
                JOIN orders o ON o.order_id = oi.order_id
                WHERE o.status = 'closed' GROUP BY m.category ORDER BY Total_Revenue DESC
            """)
            title="CATEGORY-WISE SALES BREAKDOWN"

        elif choice=='3':
            cur.execute("""
                SELECT DATE(o.created_at) AS Date, 
                COUNT(o.order_id) AS Orders, SUM(o.total) AS Total_Sales FROM orders o
                WHERE o.status = 'closed' GROUP BY DATE(o.created_at) ORDER BY Date DESC
            """)
            title="DAILY TOTAL SALES REPORT"

        # Manager-only reports start here
        elif role=='manager' and choice=='4':
            cur.execute("""
                SELECT DATE_FORMAT(o.created_at, '%Y-%m') AS Month,
                COUNT(o.order_id) AS Orders, SUM(o.total) AS Total_Revenue
                FROM orders o WHERE o.status = 'closed' GROUP BY Month ORDER BY Month DESC
            """)
            title="MONTHLY REVENUE SUMMARY"

        elif role=='manager' and choice=='5':
            cur.execute("""
                SELECT 
                ROUND(AVG(o.total), 2) AS Avg_Bill_Per_Order,
                ROUND(SUM(o.total)/COUNT(DISTINCT o.customer_mobile), 2) AS Avg_Per_Customer,
                ROUND(SUM(o.total)/COUNT(DISTINCT o.table_no), 2) AS Avg_Per_Table
                FROM orders o WHERE o.status = 'closed'
            """)
            title="AVERAGE BILL VALUE PER CUSTOMER/TABLE"

        elif role=='manager' and choice=='6':
            cur.execute("""
                SELECT HOUR(o.created_at) AS Hour, 
                COUNT(o.order_id) AS Orders, SUM(o.total) AS Revenue FROM orders o
                WHERE o.status = 'closed' GROUP BY HOUR(o.created_at) ORDER BY Orders DESC
            """)
            title="PEAK HOUR SALES ANALYSIS"

        elif role=='manager' and choice=='7':
            cur.execute("""
                SELECT s.name AS Staff, s.role AS Role,
                COUNT(o.order_id) AS Orders_Handled, SUM(o.total) AS Total_Revenue FROM orders o
                JOIN staff s ON o.staff_id = s.staff_id WHERE o.status = 'closed'
                GROUP BY s.name, s.role ORDER BY Total_Revenue DESC
            """)
            title="STAFF-WISE SALES PERFORMANCE"

        elif role=='manager' and choice=='8':
            print("\nTOTAL GST COLLECTED (DAILY / MONTHLY)")
            sub_choice = input("1. Daily  2. Monthly: ").strip()
            if sub_choice=='1':
                cur.execute("""
                    SELECT DATE(created_at) AS Date, SUM(gst) AS GST_Collected
                    FROM orders
                    WHERE status='closed' GROUP BY DATE(created_at) ORDER BY Date DESC
                """)
                title="DAILY GST COLLECTION"
            else:
                cur.execute("""
                    SELECT DATE_FORMAT(created_at,'%Y-%m') AS Month, SUM(gst) AS GST_Collected
                    FROM orders WHERE status='closed'
                    GROUP BY Month ORDER BY Month DESC
                """)
                title="MONTHLY GST COLLECTION"

        elif role=='manager' and choice=='9':
            cur.execute("""
                SELECT 
                DATE_FORMAT(o.created_at, '%Y-%m') AS Month,
                COUNT(o.order_id) AS Orders,
                SUM(o.discount) AS Total_Discount,
                SUM(o.total) AS Net_Revenue,
                ROUND(SUM(o.discount) / NULLIF(SUM(o.total + o.discount),0) * 100, 2) AS Discount_Percentage
                FROM orders o
                WHERE o.status='closed' AND o.discount > 0 GROUP BY Month ORDER BY Month DESC
            """)
            title="COUPONS / DISCOUNT IMPACT ON REVENUE"
        elif choice=='0':
            conn.close()
            return
        else:
            print("Invalid option.")
            continue
        rows = cur.fetchall()
        print(f"\n----------{title}-----------")
        if choice=='1':
            print("Item Name | Qty Sold | Revenue")
        elif choice=='2':
            print("Category | Items Sold | Revenue")
        elif choice=='3':
            print("Date | Orders | Total Sales")
        elif choice=='4':
            print("Month | Orders | Revenue")
        elif choice=='5':
            print("Avg/Order | Avg/Customer | Avg/Table")
        elif choice=='6':
            print("Hour | Orders | Revenue")
        elif choice=='7':
            print("Staff | Role | Orders | Revenue")
        elif choice=='8':
            print("Date/Month | GST Collected")
        elif choice=='9':
            print("Month | Orders | Discount | Net Revenue | Discount %")

        if not rows:
            print("No data found.")
        else:
            print("-" * 90)
            for r in rows:
                print(" | ".join(str(x) for x in r))
            print("-" * 90)

# DASHBOARDS
def manager_dashboard(mid):
    while True:
        print("\n -----------------MANAGER PANEL------------------")
        print("1.Add Admin 2.Add Staff 3.View Staff 4.View Admins 5.Deactivate Staff 6.Reactivate Staff")
        print("7.Revenue Report 8.Export Bills 9.Audit Trails 10.Manage Discounts 0.Logout")
        ch = input("Choice: ")
        if ch=='1': add_admin(mid)
        elif ch=='2': add_staff(mid,'manager')
        elif ch=='3': view_staff()
        elif ch=='4': view_admins()
        elif ch=='5': deactivate_staff(mid,'manager')
        elif ch=='6': reactivate_staff(mid,'manager')
        elif ch=='7': revenue_report('manager')
        elif ch=='8': export_billing_csv('manager')
        elif ch=='9': view_audit_trail()
        elif ch=='10': discount_dashboard(mid)
        elif ch=='0': break
        else: print("Invalid choice")

def admin_dashboard(aid):
    while True:
        print("\n -----------ADMIN PANEL------------")
        print("1.Add Staff 2.View Staff 3.Deactivate Staff 4.Reactivate Staff 5.View Menu 6.Add Menu 7.Update Menu")
        print("8.Deactivate Menu 9.Reactivate Menu 10.Revenue Report 11.Export Bills 0.Logout")
        ch=input("Choice: ")
        if ch=='1': add_staff(aid,'admin')
        elif ch=='2': view_staff()
        elif ch=='3': deactivate_staff(aid,'admin')
        elif ch=='4': reactivate_staff(aid,'admin')
        elif ch=='5': view_menu()
        elif ch=='6': add_menu_item(aid,'admin')
        elif ch=='7': update_menu_item(aid,'admin')
        elif ch=='8': deactivate_menu_item(aid,'admin')
        elif ch=='9': reactivate_menu_item(aid,'admin')
        elif ch=='10': revenue_report('admin')
        elif ch=='11': export_billing_csv('admin')
        elif ch=='0': break

def waiter_dashboard(sid):
    while True:
        print("\n------------------WAITER PANEL--------------------")
        print("1.Take Order \n2.Modify Order \n3.Close Order \n4.Export Bills \n5.View Menu \n0.Logout")
        ch=input("Choice: ")
        if ch=='1': take_order(sid)
        elif ch=='2': modify_order(sid)
        elif ch=='3': close_order('waiter',sid)
        elif ch=='4': export_billing_csv('waiter',sid)
        elif ch=='5': view_menu(False)
        elif ch=='0': break

def cashier_dashboard(sid):
    while True:
        print("\n-------- CASHIER PANEL ------------")
        print("1.Close Order 2.Export Bills 0.Logout")
        ch=input("Choice: ")
        if ch=='1': close_order('cashier',sid)
        elif ch=='2': export_billing_csv('cashier')
        elif ch=='0': break

def discount_dashboard(manager_id):
    while True:
        print("\n-----------DISCOUNT MANAGEMENT---------")
        print("1.View Discounts  2.Add Discount  3.Update Discount  4.Toggle Discount Status  0.Back")
        ch = input("Choice: ").strip()
        if ch == '1': view_discounts()
        elif ch == '2': add_discount(manager_id)
        elif ch == '3': update_discount(manager_id)
        elif ch == '4': toggle_discount_status(manager_id)
        elif ch == '0': break
        else: print("Invalid choice.")

# LOGIN & MAIN
def login():
    while True:
        print("\n1.Manager Login  \n2.Admin Login  \n3.Staff Login  \n4.Exit")
        c=input("Choice: ")
        if c=='1':
            u=input("Username: ")
            p=input("Password: ")
            conn=connect_database(); cur=conn.cursor()
            cur.execute("SELECT manager_id,name FROM manager WHERE username=%s AND password=%s",(u,p))
            r=cur.fetchone()
            conn.close()
            if r: 
                print(f"Welcome Manager {r[1]}!")
                manager_dashboard(r[0])
            else: 
                print("Invalid credentials.")
        elif c=='2':
            u=input("Username: ")
            p=input("Password: ")
            conn=connect_database()
            cur=conn.cursor()
            cur.execute("SELECT admin_id,name FROM admin WHERE username=%s AND password=%s",(u,p))
            r=cur.fetchone()
            conn.close()
            if r: 
                print(f"Welcome Admin {r[1]}!")
                admin_dashboard(r[0])
            else: 
                print("Invalid credentials.")
        elif c=='3':
            u=input("Username: ")
            p=input("Password: ")
            conn=connect_database()
            cur=conn.cursor()
            cur.execute("SELECT staff_id,name,role FROM staff WHERE username=%s AND password=%s AND status='active'",(u,p))
            r=cur.fetchone()
            conn.close()
            if r:
                print(f"Welcome {r[1]} ({r[2]})")
                if r[2]=='waiter': 
                    waiter_dashboard(r[0])
                else: 
                    cashier_dashboard(r[0])
            else: print("Invalid or inactive staff.")
        elif c=='4':
            break
        else: 
            print("Invalid choice")

def main():
    print("WELCOME TO RESTAURANT BILLING SYSTEM")
    login()

main()