select r.reader_id, r.full_name, count(*) as purchases
from analytics.fct_purchases p
join analytics.dim_readers r on r.reader_id = p.reader_id
group by r.reader_id, r.full_name
order by purchases desc, r.reader_id
limit 5
