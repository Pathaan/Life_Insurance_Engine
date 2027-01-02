# Life Insurance Pricing, Reserving Engine

# 📊 ULIP Actuarial Dashboard
D:\Actuary\Projects Actuarial_Practice\Life_insurance_engine\reports\ulip6.jpg

# 📊 ULIP Actuarial Projection

### Unit Fund & Non-Unit Fund Expected Profit Illustration

An interactive actuarial projection application built using **Python, Streamlit, Pandas and NumPy** to model the financial performance of a Unit Linked Insurance Plan (ULIP).

The application projects the Unit Fund accumulation and Non-Unit Fund expected profit over the policy term using configurable policy assumptions, premium allocation rates, expenses, investment growth, management charges and mortality rates.

---

## 🚀 Project Overview

This project demonstrates the application of actuarial modelling and Python programming in the insurance domain.

Users can modify policy assumptions through an interactive dashboard, calculate annual projections, visualize financial trends and export the results in CSV format.

The application consists of two primary modelling components:

1. **Unit Fund Projection:** Models premium allocation, bid-offer spread, investment growth and fund management charges.
2. **Non-Unit Fund Expected Profit Projection:** Estimates annual expected profit considering premium allocation costs, expenses, interest income, management charges and expected mortality costs.

## ✨ Key Features

### 1. Interactive Policy Assumptions
- Entry age
- Policy term
- Premium payment term
- Annual premium
- Sum assured
- Policy type
- Premium timing
- Death benefit structure

### 2. Unit Fund Projection
- First-year and renewal premium allocation
- Bid-offer spread deduction
- Unit fund investment growth
- Fund management charges
- Annual closing Unit Fund value

### 3. Non-Unit Fund Expected Profit
- Initial and renewal expenses
- Renewal expense inflation
- Premium less allocation cost
- Non-Unit Fund interest income
- Management charge income
- Expected death cost
- Annual expected profit

### 4. Mortality Integration
Upload an Excel or CSV mortality table containing:
- `Age`
- `qx`

The application uses the mortality rates corresponding to attained policy ages to calculate expected death costs.

### 5. Interactive Visualizations
- Unit Fund accumulation over the policy term
- Annual expected profit trends
- Annual expenses and management charges
- Expected death cost trends

### 6. Data Export
Download the calculated results as CSV files:
- Unit Fund projection
- Non-Unit Fund projection
- Combined projection

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming and actuarial calculations |
| Streamlit | Interactive web application |
| Pandas | Data manipulation and tabular projections |
| NumPy | Numerical calculations and projections |
| Excel / CSV | Mortality table input and results export |

---

## 📐 Actuarial Modelling Methodology

### A. Unit Fund Projection

The Unit Fund is projected annually based on premium allocation, bid-offer spread, investment growth and management charges.

**Step 1: Premium Allocation**


P_A= P * Allocation Rate

**Step 2: Cost of Allocation**

C_A=P_A(1-B)


Where:

- (P) = Annual premium
- (P_A) = Premium allocated
- (B) = Bid-offer spread

**Step 3: Fund Before Management Charge**


F_t^{pre}=(F_{t-1}+C_A)(1+g)


**Step 4: Management Charge**


MC_t=F_t^{pre} * m


**Step 5: Closing Unit Fund**

F_t=F_t^{pre}-MC_t


Where:

- (g) = Unit Fund growth rate
- (m) = Management charge rate
- (F_t) = Closing Unit Fund value

### B. Non-Unit Fund Expected Profit

The application calculates annual expected profit using the following approach:

**Step 1: Premium Less Allocation Cost**

P_L=P-C_A


**Step 2: Expenses**

Initial expense is applied in the first policy year.

Renewal expenses are inflated annually from the second policy year:


E_t=E_2(1+i)^{t-2}


**Step 3: Interest Income**


I_t=(P_L-E_t) * r


**Step 4: Expected Death Cost**

For the higher of Sum Assured or Fund Value benefit:

SAR_t=\max(SA-F_t,0)


EDC_t=SAR_t\times q_x


**Step 5: Annual Expected Profit**
EP_t=P_L-E_t+I_t+MC_t-EDC_t


Where:

- (SA) = Sum Assured
- (SAR_t) = Sum at Risk
- (q_x) = Mortality rate at attained age
- (EDC_t) = Expected Death Cost
- (EP_t) = Annual Expected Profit

*Note: The calculation of Sum at Risk depends on the selected death benefit structure.*

---

## 📁 Project Structure

```text
ULIP-Actuarial-Projection/
│
├── app.py
│
├── README.md
│
├── requirements.txt
│
└── mortality_table.xlsx
```

`mortality_table.xlsx` is an optional input file. Users can upload their own mortality table directly through the application.

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.9 or above
- pip
- Git (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Pathaan/Life_Insurance_Engine.git
```

### Step 2: Navigate to the Project Directory

```bash
cd ULIP-Actuarial-Projection
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**

```bash
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

---

## 📦 Requirements

Create a `requirements.txt` file containing:

```text
streamlit
pandas
numpy
openpyxl
```

---

## 📊 Application Workflow

1. Open the Streamlit application.
2. Enter the policy assumptions in the sidebar.
3. Configure allocation rates, investment growth and management charges.
4. Enter initial and renewal expense assumptions.
5. Select the death benefit structure.
6. Upload a mortality table in Excel or CSV format, if mortality-based calculations are required.
7. Click **Calculate Projections**.
8. Review the Unit Fund and Non-Unit Fund results.
9. Explore the charts and modelling notes.
10. Download the projection results as CSV files.

---

## ⚠️ Modelling Assumptions & Limitations

- The projection covers every policy year from year 1 through the full policy term.
- Premiums are received only during the premium payment term.
- Premiums are currently assumed to be received at the beginning of each policy year.
- The premium timing selector is descriptive and does not currently change calculation timing.
- Unit Fund growth is applied after premium allocation, followed by the management charge.
- The Non-Unit expected-profit calculation does not currently roll forward an opening Non-Unit Fund balance.
- Interest is calculated on the current year's premium less allocation cost and expenses.
- If no mortality table is uploaded, expected death cost is excluded from the expected-profit calculation.
- The simplified Sum at Risk treatment for the Sum Assured plus Fund Value benefit should be validated against the actual product specification.

**Disclaimer:** This application is an educational actuarial modelling and financial projection tool. It is not a validated insurance pricing, reserving, regulatory reporting or policy administration system. Results depend on the assumptions and input data supplied by the user.

---

## 🎯 Learning Objectives

This project demonstrates practical applications of:

- Life insurance and ULIP product modelling
- Actuarial cash-flow projections
- Premium allocation and expense modelling
- Mortality-based expected claims
- Expected profit calculations
- Python-based actuarial automation
- Interactive financial dashboards
- Data visualization and reporting

---

## 👨‍💻 Author

**Md Shahrukh**

Applied Statistics | Actuarial Science | Python | Insurance Modelling

---

*Built as a practical actuarial modelling project to demonstrate the integration of insurance mathematics, financial projections and Python-based application development.*