# Supply Chain & Inventory Replenishment MIS Report (Excel)

An interactive multi-warehouse inventory health and working capital MIS dashboard built in **Microsoft Excel** using **Power Query ETL**, dynamic replenishment formulas (`IFS`, Safety Stock, Reorder Point), **PivotTables**, and **Report-Connected Slicers**.

## Dashboard Preview
![MIS Dashboard Preview](images/mis_dashboard_preview.png)

## Business Problem & Key Findings
* **Total Stock Value:** ₹18,65,12,673 across 600 SKUs and 4 warehouses (`WH-MUMBAI`, `WH-NAGPUR`, `WH-NASHIK`, `WH-PUNE`).
* **Trapped Working Capital:** ₹10,30,23,178 tied up above a healthy 45-day cap across `Overstock` (₹13.86 Cr total value) and `Dead Stock` (₹1.06 Cr total value).
* **Urgent Replenishment Needs:** 292 SKUs flagged as `Stockout` or `Critical Reorder`, requiring **69,809 units** to cover supplier lead time + 14-day review cycle.

## Technical Implementation
* **Data Generation (`scripts/generate_inventory_data.py`):** Simulates two separate ERP exports (`ERP_Stock_Master.csv` and `Open_Purchase_Orders.csv`) with realistic lead times, velocity distributions, dead stock, and deliberate formatting inconsistencies.
* **Power Query ETL:** Trims/uppercases messy warehouse labels, standardizes data types, and performs a Left Outer Merge of Open POs onto the Stock Master by `SKU_ID`.
* **Dynamic Formulas (`Inventory_Master`):**
  * `Days_of_Supply` = stock / daily sales velocity (`999` for zero-velocity SKUs)
  * `Safety_Stock` = 35% buffer of lead-time demand
  * `Reorder_Point_ROP` = lead-time demand + safety stock
  * `Stock_Status` = 5-tier `IFS` classification (`Stockout`, `Critical Reorder`, `Healthy`, `Overstock`, `Dead Stock`)
  * `Recommended_Order_Qty` = exact order quantity needed net of in-transit POs
* **Interactive Dashboard (`MIS_Dashboard`):** KPI strip, Stock Value by Health Status bar chart, Warehouse Working Capital vs. Trapped Cash comparison, Top 15 Urgent Reorder Action Table, and multi-PivotTable slicers (`Category`, `Warehouse`, `Stock Status`).

## Repository Structure
* `Inventory_Replenishment_MIS.xlsx` — Complete Excel workbook with Power Query connections, formulas, and dashboard.
* `data/` — Raw simulated ERP CSV exports.
* `scripts/` — Python data generation script.
* `images/` — Dashboard preview screenshot.