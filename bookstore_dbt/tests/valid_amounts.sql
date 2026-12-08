select purchase_id from {{ ref('fct_purchases') }}
where quantity is null or quantity < 1 or unit_price is null or unit_price < 0
   or total_amount is null or total_amount <> quantity * unit_price
