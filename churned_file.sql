/*SELECT 
    CASE 
        WHEN tenure_months <= 12 THEN '0-12 Months (New)'
        WHEN tenure_months <= 24 THEN '13-24 Months (Mid)'
        WHEN tenure_months <= 48 THEN '25-48 Months (Growing)'
        ELSE '49-72 Months (Loyal)'
    END AS tenure_group,
    COUNT(*) AS total_customers,
    ROUND(AVG(monthly_charges), 2) AS avg_monthly_charges,
    ROUND(SUM(monthly_charges), 2) AS total_revenue,
    ROUND(SUM(churn_value) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM telco_customers
GROUP BY 1 
ORDER BY churn_rate_pct DESC;*/


/* Does the number of services a customer subscribes to (not which specific one) predict loyalty*/
/*
SELECT 
    (
        (online_security = 'Yes') + (online_backup = 'Yes') + 
        (device_protection = 'Yes') + (tech_support = 'Yes') + 
        (streaming_tv = 'Yes') + (streaming_movies = 'Yes')
    ) AS services_subscribed,/*it is method where query will check every column and when it is yes ,it will give boolean values like 1 for yes and 0 for no,therefore if a person has all six services then total number will be assigned 6
    COUNT(*) AS total_customers,
    SUM(churn_value) AS churned,
    ROUND(SUM(churn_value) * 100.0 / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(monthly_charges), 2) AS avg_monthly_charges
FROM telco_customers
GROUP BY services_subscribed /*at last we will group by like rows assigned with 0 values are grouped together and so on after that different aggregation function are begin performed
ORDER BY services_subscribed;
*/
/*Insight: Tests whether bundling itself (regardless of which specific add-on) is what drives stickiness. it is  seen churn drop steadily as service count rises from 0 to 5+.
/*Action Plan: Set a target of "minimum 2 services subscribed" for every new customer in the first 30 days. Sales team incentive structure should reward bundle attachment rate, not just plan upgrades — since bundle depth predicts retention better than plan tier alone.*/


/*Revenue Concentration: What % of Revenue Comes from Top 20% Customers (Pareto Analysis)*/
/*
WITH ranked_customer AS 
(SELECT customerid,monthly_charges,churn_value, 
 NTILE(5) OVER(ORDER BY monthly_charges DESC) as revenue_percentile FROM telco_customers)
SELECT 
ROUND(SUM(monthly_charges),2) as total_revenue,
ROUND(SUM(monthly_charges)*100/( SELECT SUM(monthly_charges) FROM telco_customers),2) as percentage_revenue,
ROUND(SUM(churn_value)*100/COUNT(customerid),2) as churn_percentage
FROM ranked_customer
GROUP BY revenue_percentile
ORDER BY revenue_percentile
*/
/*INSIGHT-the share of total revenue they represent AND their churn rate — the top revenue customers churn at a meaningfully high rate too, meaning the company isn't even protecting its most valuable segment.*/
/*ACTION PLAN- If Quintile 1 churn rate is anywhere close to the company average, that's a red flag — premium customers should have dedicated account management, not generic retention treatment. Recommend a VIP retention tier exclusively for top-quintile customers with proactive quarterly check-ins instead of reactive win-back offers*/


/*Within each tenure bracket, which payment/contract combos churn fastest — i.e., where is churn happening earliest in the customer lifecycle?*/
/*
SELECT 
    CASE 
        WHEN tenure_months <= 6 THEN '0-6 months'
        WHEN tenure_months <= 12 THEN '7-12 months'
    END AS early_lifecycle_stage,
    contract,
    COUNT(*) AS total_customers,
    SUM(churn_value) AS churned,
    ROUND(SUM(churn_value) * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM telco_customers
WHERE tenure_months <= 12
GROUP BY early_lifecycle_stage, contract
ORDER BY early_lifecycle_stage, churn_rate_pct DESC;
*/
/*INSIGHT-Within each tenure bracket, which payment/contract combos churn fastest — i.e., where is churn happening earliest in the customer lifecycle,churn spikes hardest in months 0-6, that's an onboarding failure, not a pricing or competitor issue.
/*ACTION-Recommend a structured 90-day onboarding journey — welcome call at day 7, usage check-in at day 30, satisfaction survey at day 60 — specifically for month-to-month signups, since they have zero contractual friction to leaving early.*/


/*Within each contract type, who are the outlier high-payers, and are THEY the ones churning (overpaying relative to peers)?
/*
SELECT 
    customerid,
    contract,
    monthly_charges,
    churn_label,
    RANK() OVER (PARTITION BY contract ORDER BY monthly_charges DESC) AS charge_rank_in_contract,
    ROUND(AVG(monthly_charges) OVER (PARTITION BY contract), 2) AS contract_avg_charge
FROM telco_customers
WHERE churn_label = 'Yes'
ORDER BY contract, charge_rank_in_contract
LIMIT 30;
*/
/*INSIGHT-These are the costliest, most preventable losses.*/
/*Action Plan- Build an automated "overpayer alert" — any customer paying 20%+ above their contract-type average should get a proactive plan review call before they reach for the cancel button, since they're financially the most painful to lose and the easiest to retain with a small discount.*/


/*By what month has the company lost 50% of all customers who will ever churn? This tells you the true "danger window" cumulatively, not just bucketed
/*
SELECT 
    tenure_months,
    SUM(churn_value) AS churned_at_this_tenure,
    SUM(SUM(churn_value)) OVER (ORDER BY tenure_months) AS cumulative_churned,
    ROUND(
        SUM(SUM(churn_value)) OVER (ORDER BY tenure_months) * 100.0 / 
        (SELECT SUM(churn_value) FROM telco_customers), 2
    ) AS cumulative_pct_of_all_churn
FROM telco_customers
GROUP BY tenure_months
ORDER BY tenure_months
LIMIT 24;
*/

/*Insight: This uses a running cumulative window function to show the exact tenure month where the company crosses 50% of total churn ever. Far more precise than bucketed groups — tells you the exact week/month to intervene.
Action Plan: Whatever month the cumulative % crosses 50% becomes your hard intervention deadline. For example, if 50% of all churn happens by month 8, the retention team's KPI should explicitly be "engage every customer before month 8" — a concrete, measurable operational target instead of a vague "reduce churn" goal.*/
