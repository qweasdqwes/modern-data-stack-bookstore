select date_trunc('month', created_at)::date as month,
       count(*) as purchases
from analytics.fct_purchases
group by 1
order by 1
