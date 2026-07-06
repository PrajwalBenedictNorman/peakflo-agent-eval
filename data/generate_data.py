import json
import random
from datetime import datetime, timedelta

random.seed(42)

First_Names=["Everleigh","Jayleen","Winter","Denver","Abigail","Maren","Junior","Bianca","Zola","Bianca"]
Last_Names=["Perry","Rogers","Salazar","Wright","Ibarra","Rice","Hubbard","Serrano","Greer","Person"]

Dispute_Reasons = [
    "Customer claims amount does not match agreed contract price",
    "Delivery was not received as per customer",
    "Duplicate invoice raised for the same order",
    "Customer disputes late fee applied",
]
totalInvoice=50
Output_dir="data"

def customer_generate(cust_id,force_name=None):
    name=force_name or f"{random.choice(First_Names)} {random.choice(Last_Names)}"
    return {
        "cust_id": cust_id,
        "cust_name": name,
        "cust_no":f"+1-{random.randint(5000000000,9999999999)}",
        "cust_history":random.choice(["no late payments in last 12 months",
            "1 late payment in last 6 months",
            "2 late payments in last 6 months",
            "consistently pays after due date",])
    }

def date_generate(start_date=60,end_date=0):
    day=random.randint(end_date,start_date)
    return (datetime.now()-timedelta(days=day)).date()


def invoice_generation(invoice_id,customer,force_status=None,force_dispute=None,missing_dispute_reason=False):
    invoice_date=date_generate(start_date=60,end_date=0)
    due_date=invoice_date+timedelta(days=20)

    status=force_status or random.choice(["pending","completed","overdue"])
    dispute=force_dispute if force_dispute is not None else (random.random() > 0.15)
    dispute_reason = None
    if dispute and not missing_dispute_reason:
        dispute_reason=random.choice(Dispute_Reasons)
    elif dispute and missing_dispute_reason:
        dispute=missing_dispute_reason

    return{
        "invoice_id":invoice_id,
         ** customer,
         "invoice_date":str(invoice_date),
         "due_date":str(due_date),
         "status":status,
        "amount": round(random.uniform(150, 5000), 2),
        "dispute": dispute,
        "dispute_reason": dispute_reason,
    }

def validate_invoice(record):
     inv_date = datetime.strptime(record["invoice_date"], "%Y-%m-%d").date()
     due_date = datetime.strptime(record["due_date"], "%Y-%m-%d").date()
     assert due_date>inv_date,f"The due date is less than invoice date"
     assert record["amount"]>0,f"Amount can't be less than 0"
     if record["dispute"] is False:
         assert record["dispute_reason"] is None,f"dispute_reason set on non-disputed invoice: {record['invoice_id']}"
         
def build_invoice():
    invoices=[]
    dispute_reason = None
    cust_a = customer_generate("CUST-1001", force_name="Rohan Verma")
    cust_b = customer_generate("CUST-1002", force_name="Rohan Sharma")
    invoices.append(invoice_generation("INV-1001", cust_a))
    invoices.append(invoice_generation("INV-1002", cust_b))
    
    cust_c = customer_generate("CUST-1003")
    invoices.append(invoice_generation("INV-1003", cust_c, force_dispute=True, missing_dispute_reason=True))
    
    cust_d = customer_generate("CUST-1004")
    cust_d["cust_history"] = "2 late payments in last 6 months"
    invoices.append(invoice_generation("INV-1004", cust_d, force_status="overdue"))
 
    cust_e = customer_generate("CUST-1005")
    invoices.append(invoice_generation("INV-1005", cust_e, force_dispute=True, missing_dispute_reason=False))
 
    next_id = 1006
    while len(invoices) < totalInvoice:
        cust = customer_generate(f"CUST-{next_id}")
        invoices.append(invoice_generation(f"INV-{next_id}", cust))
        next_id += 1
 
    for record in invoices:
        validate_invoice(record)
 
    return invoices

if __name__ == "__main__":
    invoices=build_invoice()
    
    with open(f"{Output_dir}/invoices.json","w") as f:
        json.dump(invoices,f,indent=4)