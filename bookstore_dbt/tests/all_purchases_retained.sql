select purchase_id from {{ ref('stg_purchases') }}
except
select purchase_id from {{ ref('fct_purchases') }}
