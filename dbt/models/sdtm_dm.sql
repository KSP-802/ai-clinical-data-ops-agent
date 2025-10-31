select
  'DEMO123' as studyid,
  usubjid,
  age,
  sex,
  country
from {{ ref('raw_dm') }}
where age is not null
