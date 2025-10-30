import streamlit as st
import pandas as pd
import uuid
from datetime import datetime

# --- Configuration and Initialization ---

# Set page configuration
st.set_page_config(
    page_title="Automatic Employee Management System",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize Session State for Data Storage
# Data structure: st.session_state.employees = [{'id': '...', 'name': '...', ...}, ...]
if 'employees' not in st.session_state:
    st.session_state.employees = []
    # Add some initial dummy data
    st.session_state.employees.extend([
        {
            'id': str(uuid.uuid4())[:8],
            'Name': 'Alice Johnson',
            'Department': 'Technology',
            'Position': 'Senior Developer',
            'Salary': 95000,
            'Hire Date': datetime(2020, 5, 15).strftime('%Y-%m-%d')
        },
        {
            'id': str(uuid.uuid4())[:8],
            'Name': 'Bob Williams',
            'Department': 'Marketing',
            'Position': 'Marketing Manager',
            'Salary': 72000,
            'Hire Date': datetime(2021, 1, 10).strftime('%Y-%m-%d')
        },
    ])

# Helper function to generate a unique ID
def generate_unique_id():
    return str(uuid.uuid4())[:8]

# --- Functions for CRUD Operations ---

def add_employee(name, department, position, salary, hire_date):
    """Adds a new employee record to session state."""
    new_employee = {
        'id': generate_unique_id(),
        'Name': name,
        'Department': department,
        'Position': position,
        'Salary': salary,
        'Hire Date': hire_date.strftime('%Y-%m-%d')
    }
    st.session_state.employees.append(new_employee)
    st.success(f"Employee {name} added successfully with ID: {new_employee['id']}")
    # Switch to the 'View Employees' page after adding
    st.session_state.page = 'View Employees'

def update_employee(employee_id, name, department, position, salary, hire_date):
    """Updates an existing employee record."""
    for employee in st.session_state.employees:
        if employee['id'] == employee_id:
            employee['Name'] = name
            employee['Department'] = department
            employee['Position'] = position
            employee['Salary'] = salary
            employee['Hire Date'] = hire_date.strftime('%Y-%m-%d')
            st.success(f"Employee ID {employee_id} updated successfully!")
            # Switch back to the 'View Employees' page
            st.session_state.page = 'View Employees'
            return
    st.error("Error: Employee ID not found.")

def delete_employee(employee_id):
    """Deletes an employee record."""
    original_count = len(st.session_state.employees)
    st.session_state.employees = [
        emp for emp in st.session_state.employees if emp['id'] != employee_id
    ]
    if len(st.session_state.employees) < original_count:
        st.success(f"Employee ID {employee_id} deleted successfully.")
    else:
        st.error(f"Error: Employee ID {employee_id} not found.")
    # Switch back to the 'View Employees' page
    st.session_state.page = 'View Employees'


# --- UI Pages ---

def add_employee_page():
    """Renders the form for adding a new employee."""
    st.header("➕ Add New Employee")
    st.markdown("---")

    with st.form("add_employee_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", max_chars=100, help="Required field.")
            department = st.selectbox("Department", ['Technology', 'Marketing', 'Sales', 'HR', 'Finance'], index=0)
            position = st.text_input("Position", max_chars=100)
        with col2:
            salary = st.number_input("Annual Salary ($)", min_value=10000, max_value=500000, value=60000, step=1000)
            hire_date = st.date_input("Hire Date", value=datetime.today())

        submitted = st.form_submit_button("Submit New Employee", type="primary")

        if submitted:
            if name:
                add_employee(name, department, position, salary, hire_date)
            else:
                st.error("Please enter the employee's name.")


def view_employees_page():
    """Renders the table view and filtering options."""
    st.header("📋 Employee Directory")
    st.markdown("---")

    if not st.session_state.employees:
        st.info("No employee records found. Use the sidebar to add a new employee.")
        return

    df = pd.DataFrame(st.session_state.employees)
    df = df[['id', 'Name', 'Department', 'Position', 'Salary', 'Hire Date']]
    df['Employee ID'] = df['id'] # Rename 'id' for display purposes
    df = df.drop(columns=['id'])

    # --- Filtering and Searching ---
    search_term = st.text_input("Search by Name or Position", "")
    selected_departments = st.multiselect(
        "Filter by Department",
        options=df['Department'].unique(),
        default=df['Department'].unique()
    )

    # Apply filters
    filtered_df = df[
        (df['Department'].isin(selected_departments)) &
        (
            df['Name'].str.contains(search_term, case=False) |
            df['Position'].str.contains(search_term, case=False)
        )
    ]

    st.subheader(f"Total Employees: {len(filtered_df)}")
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_order=('Employee ID', 'Name', 'Department', 'Position', 'Salary', 'Hire Date'),
        column_config={
            "Salary": st.column_config.NumberColumn(
                "Salary ($)",
                help="Annual Salary in USD",
                format="$%d",
            )
        }
    )

    # Convert DataFrame to CSV for download
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Data as CSV",
        data=csv,
        file_name='employee_directory.csv',
        mime='text/csv',
    )


def update_delete_page():
    """Renders forms for updating and deleting employees."""
    st.header("✏️ Edit/Delete Employee")
    st.markdown("---")

    employee_ids = [emp['id'] for emp in st.session_state.employees]

    if not employee_ids:
        st.info("No employees available to edit or delete.")
        return

    # User selects an employee ID
    selected_id = st.selectbox(
        "Select Employee ID to Edit/Delete",
        options=employee_ids
    )

    selected_employee = next((emp for emp in st.session_state.employees if emp['id'] == selected_id), None)

    if selected_employee:
        st.subheader(f"Editing Employee: {selected_employee['Name']} (ID: {selected_id})")

        # --- Update Form ---
        with st.form("update_employee_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Name", value=selected_employee['Name'])
                new_department = st.selectbox(
                    "Department",
                    ['Technology', 'Marketing', 'Sales', 'HR', 'Finance'],
                    index=['Technology', 'Marketing', 'Sales', 'HR', 'Finance'].index(selected_employee['Department'])
                )
                new_position = st.text_input("Position", value=selected_employee['Position'])
            with col2:
                new_salary = st.number_input("Annual Salary ($)", min_value=10000, max_value=500000, value=selected_employee['Salary'], step=1000)
                # Convert string date back to datetime.date object for the date_input
                current_date = datetime.strptime(selected_employee['Hire Date'], '%Y-%m-%d').date()
                new_hire_date = st.date_input("Hire Date", value=current_date)

            if st.form_submit_button("Update Employee", type="primary"):
                update_employee(selected_id, new_name, new_department, new_position, new_salary, new_hire_date)

        st.markdown("---")

        # --- Delete Confirmation ---
        st.subheader("Permanently Delete Employee")
        st.warning("⚠️ Deleting an employee record is irreversible.")
        if st.button(f"Delete Employee {selected_id}", type="secondary"):
            delete_employee(selected_id)

# --- Main Application Layout ---

# Sidebar for Navigation
with st.sidebar:
    st.title("👨‍💼 EMS Navigation")
    st.markdown("Welcome to the Employee Management System demo.")

    # State for page navigation
    if 'page' not in st.session_state:
        st.session_state.page = 'View Employees'

    # Navigation Radio Button
    page_selection = st.radio(
        "Go to",
        ('View Employees', 'Add New Employee', 'Edit/Delete Employee'),
        index=('View Employees', 'Add New Employee', 'Edit/Delete Employee').index(st.session_state.page)
    )
    st.session_state.page = page_selection

    st.markdown("---")
    st.caption("Data stored in Streamlit Session State (in-memory only).")


# Main Content Router
if st.session_state.page == 'View Employees':
    view_employees_page()
elif st.session_state.page == 'Add New Employee':
    add_employee_page()
elif st.session_state.page == 'Edit/Delete Employee':
    update_delete_page()
