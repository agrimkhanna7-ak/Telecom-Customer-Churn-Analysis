import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
df=pd.read_excel("Telco_customer_churn.xlsx")
print(df.shape)#tells the no of rows and columns
print(df.head())#shows the first 5 rows of dataframe
print(df.info())#shows total number of non-null values and data types of each column
print(df.describe())#gives the statistical summary of the numerical columns in the dataframe like count, mean, std, min, 25%, 50%, 75% and max values
print(df.isnull().sum())#gives the count of missing values in each column. It will return a series with column names as index and the count of missing values as values. This is useful for identifying which columns have missing data and how many missing values they contain.

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace('[^a-z0-9_]', '_', regex=True)#it will replace any character that is not a letter, number, or underscore with an underscore and regex is a pattern decoder means if regex=true then it will take [0-9] as a pattern or range but if regex=false then it will take [0-9] as a string
    .str.replace('_+', '_', regex=True)#it will replace multiple underscores with a single underscore
)
print(df.columns)

#converting the mothly charge column to numeric
df['monthly_charges'] = pd.to_numeric(df['monthly_charges'], errors='coerce')#errors='coerce' will convert any non-numeric values to NaN

df_clean = df.copy()

df_clean["total_charges"] = pd.to_numeric(df_clean["total_charges"], errors="coerce")

print("Missing values after converting TotalCharges:")
print(df_clean["total_charges"].isna().sum()[df_clean["total_charges"].isna().sum() > 0])#df_clean.isna().sum() will give the sum of null values or missing values per column and [df_clean.isna().sum() > 0] will filter out only those columns which have missing values>0

print(df_clean[df_clean["total_charges"].isna()])

df_clean["total_charges"] = df_clean["total_charges"].fillna(0)

print("Remaining missing values:", df_clean["total_charges"].isna().sum())

#now doig the exploratory data analysis(EDA)



#The first goal is to understand the overall churn rate and how churn differs across customer groups.
churn_count = df_clean["churn_label"].value_counts()#coutning the number of customers who have churned and those who have not churned
print(churn_count)

churn_rate=df_clean["churn_value"].mean()*100#finding the mean of churn_value column and multiplying it by 100 to get the percentage of customers who have churned
print(f"churn_rate is {churn_rate:.2f}%")

churn_count.plot(kind="bar")#kind=bar tells that make the bar graph and it will automatically take the index of churn_count as x-axis and the values as y-axis
plt.title("Customer Churn Counts")
plt.xlabel("Churn")
plt.ylabel("Number of Customers")
plt.xticks(rotation=0)#labels directly beneath the  bars (like yes and no).sometimes pandas rotate the labels to make them fit better but here we want them to be horizontal so we set rotation to 0
#plt.show()



#ANALYSING CHURN ON THE BASIS OF CONTRACT TYPE
contract_churn = (
    df_clean
    .groupby("contract")['churn_value']
    .agg(customer_count="count", churn_rate="mean")
    .sort_values("churn_rate", ascending=False)
)
contract_churn["churn_rate_%"] = contract_churn["churn_rate"] * 100
print(contract_churn[["customer_count", "churn_rate_%"]])

#plt.clf()#clears the current figure to prepare for a new plot. This is useful when you want to create multiple plots in the same script without them overlapping or interfering with each other.
contract_churn["churn_rate_%"].plot(kind="bar")
plt.title("Churn Rate by Contract Type")
plt.xlabel("Contract Type")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=45)#slightly rotate the x axis labels
#plt.show()
#insight-Month-to-month customers can cancel at the end of any 30-day cycle with zero financial penalty. They have the highest mobility and the lowest loyalty.
#action-marketing team offer small incentives (like a $5 monthly discount or a free streaming service module) to entice month-to-month users to transition into a 1-year contract.



#ANALYSING CHURN ON THE BASIS OF TENURE
df_clean["tenure_group"] = pd.cut(
    df_clean["tenure_months"],#cut the column tenure into bins and assign labels to each bin
    bins=[-1, 12, 24, 48, 72],#if tenure is 5 then it will fallso between -1 to 12 so it will assigned label 0-12 months and if tenure is 30 then it will fall between 24 to 48 so it will assigned label 25-48 months and so on
    labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"]#labels assigned ofr each bin
)
tenure_churn = (
    df_clean
    .groupby("tenure_group", observed=False)["churn_value"]#firstly it will group the data ont the basis of bins,observed=False tells pandas that even if any category doesnt have anything means if it has 0 customers then also show it in output.otherwise if obseved=true is their, then it will show only that bins that have some customers and will skpi bins with 0 customers
    .agg(customer_count="count", churn_rate="mean")#count the no of customers in each bin and also find the mean of 1 nad 0 in churn_vale column
)
tenure_churn["churn_rate_%"] = tenure_churn["churn_rate"] * 100
print(tenure_churn[["customer_count", "churn_rate_%"]])

plt.clf()
tenure_churn["churn_rate_%"].plot(kind="bar")
plt.title("Churn Rate by Tenure Group")
plt.xlabel("Tenure Group")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=45)
#plt.show()
#insight- data shows that the first year of a customer's lifecycle is the most critical critical risk window. If we can successfully onboard a customer and keep them past the 12-month mark, their likelihood of churning drops significantly.  
#action-proactive customer success interventions should target accounts in their first 6 to 12 months rather than older, established accounts."



#ANALYSING CHURN ON THE BASIS OF MONTHLY CHARGES
#Are customers leaving because the services are too expensive
print(df_clean.groupby("churn_label")["monthly_charges"].describe())

df_clean.boxplot(column="monthly_charges", by="churn_label")
plt.title("Monthly Charges by Churn Status")
plt.suptitle("")
plt.xlabel("Churn")
plt.ylabel("Monthly Charges")
#plt.show()
#insight-Higher monthly bills are a strong leading indicator of churn. Customers are highly price-sensitive, meaning high-tier pricing plans or uncompetitive rate hikes are actively driving users away to cheaper competitors."
#action-Instead of dropping the price, look at what services are included. Propose bundling high-charge customers with free "sticky" add-ons that have low cost-to-company but high perceived value (e.g., a free streaming subscription, tech support, or device insurance).



#ANALYSING ON THE BASIS OF INTERNET SERVICES
internet_churn = (
    df_clean
    .groupby("internet_service")["churn_value"]
    .agg(customer_count="count", churn_rate="mean")
    .sort_values("churn_rate", ascending=False)
)
internet_churn["churn_rate_%"] = internet_churn["churn_rate"] * 100
print(internet_churn[["customer_count", "churn_rate_%"]])

plt.clf()
internet_churn["churn_rate_%"].plot(kind="bar")
plt.title("Churn Rate by Internet Service")
plt.xlabel("Internet Service")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=45)
#plt.show()
#insight-Fiber optic service is premium and costs significantly more than DSL.previous analysis on monthly charges tells us that high charges drive churn. This means  Fiber Optic customers are likely the exact same high-paying, high-risk customers . They are paying a premium but might not feel they are getting enough value.
#action-For high-risk, high-paying customers, consider offering a loyalty program that rewards them for staying with the company. This could include discounts on their monthly bill, free add-ons, or exclusive access to new services. Additionally, ensure that customer support is top-notch for these customers, as they are likely to have higher expectations given their premium service.




#ANALYSING CHURN ON THE BASIS OF PAYMENT METHOD
payment_churn = (
    df_clean
    .groupby("payment_method")["churn_value"]
    .agg(customer_count="count", churn_rate="mean")
    .sort_values("churn_rate", ascending=False)
)
payment_churn["churn_rate_%"] = payment_churn["churn_rate"] * 100
print(payment_churn[["customer_count", "churn_rate_%"]])

plt.clf()
payment_churn["churn_rate_%"].plot(kind="bar")
plt.title("Churn Rate by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=45, ha="right")
#plt.show()
#insight-Unlike modern credit card auto-pay, an "Electronic Check" option in legacy telecom systems often requires the customer to log into the website every single month, review the bill, and authorize the bank transfer. #this is a huge friction point for customers, and many will simply not bother to pay the bill, resulting in churn.
#action-Recommend that the marketing team target all current "Electronic Check" users with a financial incentive to switch to Credit Card Auto-Pay or Paperless Direct Debit (e.g., "Switch to paperless auto-pay today and save $5 on your next 3 bills").



#if doing the analysis same way so instead of writing the same code again and again we can write a function and call it whenever we want to do the analysis on any column

def churn_summary(column):
    summary = (
        df_clean
        .groupby(column)["churn_value"]
        .agg(customer_count="count", churn_rate="mean")
        .sort_values("churn_rate", ascending=False)
    )

    summary["churn_rate_%"] = summary["churn_rate"] * 100

    return summary[["customer_count", "churn_rate_%"]]

#function is being created ,now we can do the furhur analysis using this function by passing the column name as an argument to the function

#ANALYSING CHURN ON THE BASIS OF ONLINE SECURITY
print(churn_summary("online_security"))
#insight-Online Security is what being called a "Sticky Product. When a customer sets up security software, antivirus, or malware protection through their telecom provider, it takes work to install and configure it on their home computers and phones.If they think about switching to a competitor, they realize, they'll lose security shield, and they’ll have to set up everything all over again on  family's devices. That hassle creates a psychological and technical barrier to leaving. It increases their switching costs.
#action-Recommend that the company bundle Online Security into every new internet plan for free for the first 3 to 6 months. During the customer onboarding process, the installation team or the mobile app should heavily prompt the user to download and activate the security software. This will get more customers to set up the sticky product, which will increase retention rates. After the free trial period, customers will be more likely to pay for the add-on rather than lose it and have to go through the hassle of setting it up again with a new provider.



#ANALYSING CHURN ON THE BASIS OF TECH SUPPORT
print(churn_summary("tech_support"))
#insight-just like Online Security, Tech Support makes a provider "sticky." If a customer knows that the company's tech team holds the keys to fixing their smart home devices, Wi-Fi meshes, or work-from-home setups, they are highly hesitant to change providers and lose that tech safety net.
#action-Recommend that the company stops selling "naked" high-speed internet. Instead, create a premium tier that automatically includes Tech Support and Online Security built into the price.



#ANALYSING CHURN ON THE BASIS OF PAPERLESS BILLING
print(churn_summary("paperless_billing"))
#insight-Traditional paper bills sit on a counter or a desk. They require physical interaction—opening the envelope, looking at it, and filing it away. This physically embeds the company into the customer's household footprint.The Impact: Paperless bills are sent to email inboxes where they are easily buried, ignored, or routed straight to a "Promotions" folder. Customers with low brand engagement are much easier for competitors to poach because they have no active relationship with the provider.
#action-Since paperless billing saves the company massive amounts of money on printing and postage,   it cannot be  recommend going back to paper. Instead,  presentation should focus on optimizing digital communication,Push critical accounts (like month-to-month users on paperless billing) to download the company's mobile app, and use direct mobile push notifications to offer contract upgrades or customer satisfaction surveys.



#ANALYSING CHURN ON THE BASIS OF RISK SCORE
df_clean["Risk_Factor_Count"] = 0

df_clean["Risk_Factor_Count"] += (df_clean["contract"] == "month-to-month").astype(int)
df_clean["Risk_Factor_Count"] += (df_clean["tenure_months"] <= 12).astype(int)
df_clean["Risk_Factor_Count"] += (df_clean["internet_service"] == "Fiber optic").astype(int)
df_clean["Risk_Factor_Count"] += (df_clean["payment_method"] == "Electronic check").astype(int)
df_clean["Risk_Factor_Count"] += (df_clean["monthly_charges"] > df_clean["monthly_charges"].median()).astype(int)

risk_churn = (
    df_clean
    .groupby("Risk_Factor_Count")["churn_value"]
    .agg(customer_count="count", churn_rate="mean")
)
risk_churn["churn_rate_%"] = risk_churn["churn_rate"] * 100
print(risk_churn[["customer_count", "churn_rate_%"]])

plt.clf()
risk_churn["churn_rate_%"].plot(kind="bar")
plt.title("Churn Rate by Number of Risk Factors")
plt.xlabel("Number of Risk Factors")
plt.ylabel("Churn Rate (%)")
plt.xticks(rotation=0)
plt.show()
#insight-Instead of blanketing all customers with generic discounts, our company should use this 0-to-5 Risk Score to prioritize budget. We recommend pulling a daily list of all active customers with a Risk Score of 4 or 5 and passing them immediately to a specialized retention squad. Fixing even one or two flags for this specific high-density group (e.g., moving them from electronic check to automatic credit card) will yield the highest return on investment for reducing overall company churn."
#action-Pull a daily list of all active customers with a Risk Score of 4 or 5 and pass them immediately to a specialized retention squad. Fixing even one or two flags for this specific high-density group (e.g., moving them from electronic check to automatic credit card) will yield the highest return on investment for reducing overall company churn."

#CONCLUSION
'''The overall churn rate is 26.54%. The analysis found that churn is especially high among month-to-month customers, newer customers, fiber optic customers, electronic check users, customers with higher monthly charges, and customers without support or protection services.

The most important early findings are:

Month-to-month customers have much higher churn than one-year or two-year contract customers.
New customers are at greater risk, especially those with 0-12 months of tenure.
Churned customers tend to have higher monthly charges.
Fiber optic customers and electronic check users show high churn rates.
Customers without online security or tech support are more likely to churn.
Churn risk increases sharply when multiple risk factors are combined.'''


#now exporting the cleaned dataset
df_clean.to_csv("telco_churn_cleaned.csv", index=False)

print("Cleaned dataset saved as telco_churn_cleaned.csv")
print("Final shape:", df_clean.shape)

# CLTV analysis 
cltv_churn = df_clean.groupby("churn_label")["cltv"].describe()
print(cltv_churn)

'''The company is losing customers who still had significant lifetime value remaining. The average churned customer had a CLTV of ₹4,149 — meaning the business lost that entire future revenue stream for each of the 1,869 customers who left."

Quick business impact calculation:
Churned customers        →  1,869
Average CLTV lost        →  ₹4,149 per customer
Total CLTV at risk       →  1,869 × 4,149 = ₹7,75,44,081

"Identified ₹7.75 Crore in customer lifetime value at risk through churn analysis"'''

#now transferring the cleaned database to mysql for furthur analysis and insights
from sqlalchemy import create_engine
from urllib.parse import quote_plus

username = "root"
password = quote_plus("12345")  # your password is already 12345
host = "localhost"
port = "3306"
database = "telecom_db"  # ← only change this to telecom_db

engine = create_engine(
    f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}",
    echo=False  # ← change to False so it doesnt print all SQL logs
)

# Push cleaned dataframe to MySQL
df_clean.to_sql("telco_customers", con=engine, if_exists="replace", index=False)

print(" Data pushed to MySQL successfully!")
print(f"Total rows: {len(df_clean)}")