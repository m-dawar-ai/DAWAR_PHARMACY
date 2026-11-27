from io import BytesIO, StringIO
from datetime import date
import csv
import hmac
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


from database import Database
import streamlit as st
from main import Pharmacy, Medicine, Customer

def create_receipt_pdf(receipt):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("DAWAR PHARMACY", styles["Title"])
    )

    content.append(
        Paragraph("Medicine Sales Receipt", styles["Heading2"])
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"Customer: {receipt['customer']}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Phone: {receipt['phone']}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    table_data = [
        ["Medicine", "Quantity", "Subtotal"]
    ]

    for item in receipt["items"]:
        table_data.append([
            item["name"],
            str(item["quantity"]),
            f"Rs. {item['subtotal']:.2f}"
        ])

    table = Table(table_data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    content.append(table)
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"<b>Total Amount: Rs. {receipt['total']:.2f}</b>",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 30))

    content.append(
        Paragraph(
            "Thank you for shopping with Dawar Pharmacy!",
            styles["Normal"]
        )
    )

    pdf.build(content)

    buffer.seek(0)

    return buffer


# Page configuration
st.set_page_config(
    page_title="dawar-pharmacy",
    page_icon="💊",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #f5f8f7;
    }

    [data-testid="stSidebar"] {
        background-color: #123b32;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #123b32;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# Create Pharmacy object only once
if "database" not in st.session_state:
    st.session_state.database = Database()

db = st.session_state.database

if "pharmacy" not in st.session_state:
    pharmacy = Pharmacy()

    # Load saved medicines
    for data in db.load_medicines():
        medicine = Medicine(
            data["medicine_id"],
            data["name"],
            data["price"],
            data["quantity"],
            data.get("expiry_date")
        )

        pharmacy.inventory.add_medicine(medicine)

    # Load previous sales
    pharmacy.bill.sales = db.load_sales()

    st.session_state.pharmacy = pharmacy

pharmacy = st.session_state.pharmacy

# Admin authentication state
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# Sidebar
st.sidebar.title("💊 DAWAR-PHARMACY")
st.sidebar.caption("Management Dashboard")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Inventory",
        "Shopping Cart",
        "Billing",
        "Sales History",
        "Admin Login"
    ]
)

if st.session_state.admin_logged_in:
    st.sidebar.success("Admin logged in")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.admin_logged_in = False
        st.rerun()
else:
    st.sidebar.caption("Admin not logged in")

st.sidebar.divider()
st.sidebar.caption("Smart Pharmacy Management System")


# Admin Login page
if page == "Admin Login":

    st.title("🔐 Administrator Login")
    st.caption("Sign in to manage pharmacy inventory.")

    if st.session_state.admin_logged_in:
        st.success("You are logged in as administrator.")
        if st.button("Logout"):
            st.session_state.admin_logged_in = False
            st.rerun()
    else:
        with st.form("admin_login_form"):
            username = st.text_input("Admin Username")
            password = st.text_input(
                "Admin Password",
                type="password"
            )
            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:
            try:
                correct_username = st.secrets["ADMIN_USERNAME"]
                correct_password = st.secrets["ADMIN_PASSWORD"]
            except Exception:
                st.error(
                    "Admin credentials are not configured. "
                    "Create .streamlit/secrets.toml as shown in the setup instructions."
                )
            else:
                username_ok = hmac.compare_digest(
                    username,
                    str(correct_username)
                )
                password_ok = hmac.compare_digest(
                    password,
                    str(correct_password)
                )

                if username_ok and password_ok:
                    st.session_state.admin_logged_in = True
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")


# Dashboard page
if page == "Dashboard":

    st.markdown(
        '<p class="main-title">Dashboard Overview</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Welcome to your pharmacy management system.</p>',
        unsafe_allow_html=True
    )

    st.write("")

    # Get statistics from Pharmacy class
    stats = pharmacy.get_dashboard_stats()

    # Statistics cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Medicines",
        stats["total_medicines"]
    )

    col2.metric(
        "Total Stock Units",
        stats["total_stock"]
    )

    col3.metric(
        "Stock Value",
        f"Rs. {stats['stock_value']:,.2f}"
    )

    col4.metric(
        "Total Sales",
        f"Rs. {stats['total_sales']:,.2f}"
    )

    st.write("")
    st.subheader("Inventory Overview")

    medicines = pharmacy.inventory.display_medicines()

    if medicines:
        st.dataframe(
            medicines,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Your inventory is currently empty. Add medicines from the Inventory section.")

    # Low stock notifications
    st.subheader("⚠️ Low Stock Notifications")

    low_stock = pharmacy.inventory.low_stock_alert()

    if low_stock:
        for medicine in low_stock:
            st.warning(
                f"{medicine.name}: Only {medicine.quantity} units remaining!"
            )
    else:
        st.success("All medicines have sufficient stock.")

    # Expiry notifications
    st.subheader("⏳ Medicine Expiry Notifications")

    expired_medicines = pharmacy.inventory.expired_medicines()
    expiring_soon = pharmacy.inventory.expiring_soon(days=30)

    if expired_medicines:
        for medicine in expired_medicines:
            st.error(
                f"{medicine.name} (ID: {medicine.medicine_id}) "
                f"expired on {medicine.expiry_date}. Do not sell."
            )
    else:
        st.success("No expired medicines found.")

    if expiring_soon:
        for medicine in expiring_soon:
            st.warning(
                f"{medicine.name} (ID: {medicine.medicine_id}) "
                f"will expire on {medicine.expiry_date}."
            )
    else:
        st.success("No medicines are expiring within the next 30 days.")


# Other pages (we will build these next)

elif page == "Inventory":

    if not st.session_state.admin_logged_in:
        st.warning("Administrator login is required to manage inventory.")
        st.info("Open the Admin Login page from the sidebar.")
        st.stop()

    st.title("📦 Medicine Inventory")
    st.caption("Manage your pharmacy medicines and stock.")

    # Add Medicine
    st.subheader("➕ Add New Medicine")

    with st.form("add_medicine_form"):

        col1, col2 = st.columns(2)

        with col1:
            medicine_id = st.number_input(
                "Medicine ID",
                min_value=1,
                step=1
            )

            medicine_name = st.text_input(
                "Medicine Name"
            )

        with col2:
            price = st.number_input(
                "Price (Rs.)",
                min_value=0.01,
                value=50.0,
                step=1.0
            )

            quantity = st.number_input(
                "Available Quantity",
                min_value=0,
                step=1
            )

            expiry_date = st.date_input(
                "Medicine Expiry Date",
                value=date.today(),
                help="Select the expiry date printed on the medicine packaging."
            )

        add_button = st.form_submit_button(
            "Add Medicine",
            use_container_width=True
        )

        if add_button:
            if not medicine_name.strip():
                st.error("Please enter a medicine name!")
            else:
                medicine = Medicine(
                    int(medicine_id),
                    medicine_name.strip(),
                    price,
                    int(quantity),
                    expiry_date.isoformat()
                )

                success, message = pharmacy.inventory.add_medicine(medicine)

                if success:
                    db.save_medicine(medicine)
                    st.success(message)
                else:
                    st.error(message)

    st.divider()

    # Display Inventory
    st.subheader("📋 All Medicines")

    medicines = pharmacy.inventory.display_medicines()

    if medicines:
        st.dataframe(
            medicines,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No medicines available. Add your first medicine.")

    st.divider()

    # Search Medicine
    st.subheader("🔍 Search Medicine")

    with st.form("search_medicine_form"):
        search_id = st.number_input(
            "Enter Medicine ID",
            min_value=1,
            step=1,
            key="search_id"
        )

        search_button = st.form_submit_button("Search")

        if search_button:
            result = pharmacy.inventory.search_medicine(
                int(search_id)
            )

            if result:
                st.success("Medicine found!")
                st.json(result.display_info())
            else:
                st.error("Medicine not found!")

    st.divider()

    # Update Stock
    st.subheader("🔄 Update Medicine Stock")

    with st.form("update_stock_form"):
        update_id = st.number_input(
            "Medicine ID",
            min_value=1,
            step=1,
            key="update_id"
        )

        new_quantity = st.number_input(
            "New Stock Quantity",
            min_value=0,
            step=1,
            key="new_quantity"
        )

        update_button = st.form_submit_button("Update Stock")

        if update_button:
            success, message = pharmacy.inventory.update_stock(
                int(update_id),
                int(new_quantity)
            )

            if success:
                updated_medicine = pharmacy.inventory.search_medicine(
                    int(update_id)
                )
                db.update_stock(updated_medicine)
                st.success(message)
            else:
                st.error(message)

    st.divider()

    # Delete Medicine
    st.subheader("🗑️ Delete Medicine")

    with st.form("delete_medicine_form"):
        delete_id = st.number_input(
            "Medicine ID to Delete",
            min_value=1,
            step=1,
            key="delete_id"
        )

        delete_button = st.form_submit_button("Delete Medicine")

        if delete_button:
            success, message = pharmacy.inventory.delete_medicine(
                int(delete_id)
            )

            if success:
                db.delete_medicine(int(delete_id))
                st.success(message)
            else:
                st.error(message)

elif page == "Shopping Cart":

    st.title("🛒 Shopping Cart")
    st.caption("Add medicines and manage purchase quantities.")

    medicines = pharmacy.inventory.medicines

    if not medicines:
        st.warning("Please add medicines to your inventory first.")

    else:
        # Select medicine
        medicine_options = {
            f"{m.name} (ID: {m.medicine_id})": m
            for m in medicines
        }

        st.subheader("➕ Add Medicine to Cart")

        with st.form("cart_form"):

            selected_name = st.selectbox(
                "Select Medicine",
                list(medicine_options.keys())
            )

            selected_medicine = medicine_options[selected_name]

            st.write(f"Price: Rs. {selected_medicine.price:.2f}")
            st.write(f"Available Stock: {selected_medicine.quantity}")
            st.write(
                "Expiry Date:",
                selected_medicine.expiry_date or "Not set"
            )

            cart_quantity = st.number_input(
                "Enter Quantity",
                min_value=1,
                max_value=max(1, selected_medicine.quantity),
                step=1
            )

            add_button = st.form_submit_button(
                "Add to Cart",
                use_container_width=True
            )

            if add_button:
                if selected_medicine.quantity == 0:
                    st.error("This medicine is out of stock!")
                else:
                    success, message = pharmacy.cart.add_to_cart(
                        selected_medicine,
                        int(cart_quantity)
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        st.divider()

        # Display cart
        st.subheader("📋 Cart Items")

        if pharmacy.cart.items:

            cart_data = []

            for item in pharmacy.cart.items:
                medicine = item["medicine"]
                quantity = item["quantity"]

                cart_data.append({
                    "Medicine ID": medicine.medicine_id,
                    "Medicine": medicine.name,
                    "Price": medicine.price,
                    "Quantity": quantity,
                    "Subtotal": medicine.price * quantity
                })

            st.dataframe(
                cart_data,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Amount",
                f"Rs. {pharmacy.cart.calculate_total():,.2f}"
            )

            st.divider()

            # Remove item
            st.subheader("🗑️ Remove Cart Item")

            remove_id = st.selectbox(
                "Select Medicine ID to Remove",
                [item["medicine"].medicine_id
                 for item in pharmacy.cart.items]
            )

            if st.button("Remove Selected Item"):
                success, message = pharmacy.cart.remove_from_cart(
                    remove_id
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        else:
            st.info("Your shopping cart is empty.")


elif page == "Billing":

    st.title("🧾 Pharmacy Billing")
    st.caption("Generate customer bills and complete purchases.")

    # Display cart summary
    st.subheader("Purchase Summary")

    if not pharmacy.cart.items:
        st.warning("Your shopping cart is empty. Add medicines first.")

    else:
        cart_data = []

        for item in pharmacy.cart.items:
            medicine = item["medicine"]
            quantity = item["quantity"]

            cart_data.append({
                "Medicine": medicine.name,
                "Price": medicine.price,
                "Quantity": quantity,
                "Subtotal": medicine.price * quantity
            })

        st.dataframe(
            cart_data,
            use_container_width=True,
            hide_index=True
        )

        total = pharmacy.cart.calculate_total()

        st.metric("Total Bill Amount", f"Rs. {total:,.2f}")

        st.divider()

        # Customer Information
        st.subheader("👤 Customer Information")

        with st.form("billing_form"):

            customer_name = st.text_input("Customer Name")
            customer_phone = st.text_input("Phone Number")

            generate_button = st.form_submit_button(
                "Generate Bill",
                use_container_width=True
            )

        if generate_button:

            if not customer_name.strip():
                st.error("Please enter customer name!")

            elif not customer_phone.strip():
                st.error("Please enter customer phone number!")

            else:
                customer_id = len(pharmacy.bill.sales) + 1

                customer = Customer(
                    customer_id,
                    customer_name.strip(),
                    customer_phone.strip()
                )

                bill_data = pharmacy.bill.generate_bill(
                    customer,
                    pharmacy.cart
                )

                if bill_data:
                    db.complete_sale(
                        bill_data,
                        pharmacy.inventory.medicines
                    )

                    st.session_state.last_bill = bill_data
                    st.success("Bill generated successfully!")
                    st.rerun()
                else:
                    st.error("Unable to generate bill. Please check stock.")

    # Display Generated Receipt
    if "last_bill" in st.session_state:

        receipt = st.session_state.last_bill

        st.divider()
        st.subheader("✅Pharmacy Receipt")

        st.markdown("### DAWAR PHARMACY")
        st.write("Customer:", receipt["customer"])
        st.write("Phone:", receipt["phone"])

        receipt_data = []

        for item in receipt["items"]:
            receipt_data.append({
                "Medicine": item["name"],
                "Quantity": item["quantity"],
                "Subtotal": item["subtotal"]
            })

        st.dataframe(
            receipt_data,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            f"Total Amount: Rs. {receipt['total']:,.2f}"
        )

        st.download_button(
            "📄 Download Receipt PDF",
            data=create_receipt_pdf(receipt),
            file_name="Dawar_Pharmacy_Receipt.pdf",
            mime="application/pdf"
        )


        st.caption("Thank you for shopping with Smart Pharmacy!")


    st.subheader("📚 Previous Receipts")

    previous_sales = db.load_sales()

    if previous_sales:

        selected_receipt = st.selectbox(
            "Select Previous Receipt",
            previous_sales,
            format_func=lambda sale: (
                f"Sale #{sale['sale_id']} - "
                f"{sale['customer']} - "
                f"Rs. {sale['total']:,.2f}"
            ),
            key="previous_receipt"
        )

        st.write("Customer:", selected_receipt["customer"])
        st.write("Phone:", selected_receipt["phone"])

        previous_items = []

        for item in selected_receipt["items"]:
            previous_items.append({
                "Medicine": item["name"],
                "Quantity": item["quantity"],
                "Subtotal": item["subtotal"]
            })

        st.dataframe(
            previous_items,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            f"Total Amount: Rs. {selected_receipt['total']:,.2f}"
        )

        st.download_button(
            label="📄 Download Previous Receipt PDF",
            data=create_receipt_pdf(selected_receipt),
            file_name=f"Receipt_{selected_receipt['sale_id']}.pdf",
            mime="application/pdf",
            key="previous_receipt_pdf"
        )

    else:
        st.info("No previous receipts available.")


elif page == "Sales History":

    st.title("📊 Sales History & Analytics")
    st.caption("Monitor pharmacy transactions and revenue.")

    # Retrieve sales records
    sales = pharmacy.bill.show_sales_history()

    if not sales:
        st.info("No sales transactions available yet.")

    else:
        # Calculate statistics
        total_sales = len(sales)

        total_revenue = sum(
            sale["total"] for sale in sales
        )

        average_sale = total_revenue / total_sales

        total_items = sum(
            item["quantity"]
            for sale in sales
            for item in sale["items"]
        )

        # Statistics cards
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Transactions", total_sales)

        col2.metric(
            "Total Revenue",
            f"Rs. {total_revenue:,.2f}"
        )

        col3.metric(
            "Average Sale",
            f"Rs. {average_sale:,.2f}"
        )

        col4.metric("Items Sold", total_items)

        st.divider()

        # Sales History Table
        st.subheader("📋 Transaction History")

        sales_data = []

        for index, sale in enumerate(sales, start=1):

            sales_data.append({
                "Sale ID": index,
                "Customer": sale["customer"],
                "Phone": sale["phone"],
                "Items": len(sale["items"]),
                "Total Amount": sale["total"]
            })

        st.dataframe(
            sales_data,
            use_container_width=True,
            hide_index=True
        )

        csv_buffer = StringIO()
        csv_writer = csv.DictWriter(
            csv_buffer,
            fieldnames=[
                "Sale ID",
                "Customer",
                "Phone",
                "Items",
                "Total Amount"
            ]
        )
        csv_writer.writeheader()
        csv_writer.writerows(sales_data)
        csv_data = csv_buffer.getvalue().encode("utf-8-sig")

        st.download_button(
            label="📥 Download Sales History CSV",
            data=csv_data,
            file_name="Dawar_Pharmacy_Sales_History.csv",
            mime="text/csv"
        )

        st.divider()

        # Revenue Chart
        st.subheader("📈 Revenue Overview")

        chart_data = {
            f"Sale {index}": sale["total"]
            for index, sale in enumerate(sales, start=1)
        }

        st.bar_chart(chart_data)

        st.divider()

        # Individual sale details
        st.subheader("🔎 Transaction Details")

        selected_sale = st.selectbox(
            "Select Sale",
            range(len(sales)),
            format_func=lambda i: (
                f"Sale {i + 1} - {sales[i]['customer']}"
            )
        )

        sale = sales[selected_sale]

        st.write("Customer:", sale["customer"])
        st.write("Phone:", sale["phone"])

        details = []

        for item in sale["items"]:
            details.append({
                "Medicine": item["name"],
                "Quantity": item["quantity"],
                "Subtotal": item["subtotal"]
            })

        st.dataframe(
            details,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            f"Transaction Total: Rs. {sale['total']:,.2f}"
        )

        st.download_button(
            label="📄 Download Selected Receipt PDF",
            data=create_receipt_pdf(sale),
            file_name=f"Receipt_{sale.get('sale_id', selected_sale + 1)}.pdf",
            mime="application/pdf",
            key="sales_history_receipt_pdf"
        )

