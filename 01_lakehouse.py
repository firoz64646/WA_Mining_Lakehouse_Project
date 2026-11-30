# Databricks notebook source
# MAGIC %md
# MAGIC # WA mining lakehouse — deploy in your own workspace
# COMMAND ----------
from pyspark.sql import functions as F
import re
# Choose an existing catalog you own; upload CSVs to its landing volume.
dbutils.widgets.text('catalog','workspace')
c=dbutils.widgets.get('catalog')
assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',c)
for schema in ['landing','bronze','silver','gold']:
    spark.sql(f'CREATE SCHEMA IF NOT EXISTS {c}.{schema}')
spark.sql(f'CREATE VOLUME IF NOT EXISTS {c}.landing.raw')
base=f'/Volumes/{c}/landing/raw'
print('Upload mining.csv and full KEV CSV (named kev.csv) to',base)
# COMMAND ----------
# Run after uploading files. Snapshot replacement is intentional, not streaming.
for name,file in [('mining','mining.csv'),('kev','kev.csv')]:
    raw=(spark.read.option('header',True).option('multiLine',True).option('escape','"').option('mode','FAILFAST').csv(f'{base}/{file}'))
    assert raw.count()>0
    raw=raw.withColumn('source_file',F.lit(file)).withColumn('ingested_at',F.current_timestamp())
    raw.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable(f'{c}.bronze.{name}')
# COMMAND ----------
m=spark.table(f'{c}.bronze.mining')
assert m.count()==m.select('commodity').distinct().count()
assert m.filter(F.col('commodity').isNull() | F.col('unit').isNull()).count()==0
parts=[]
for y in [2024,2025]:
    parts.append(m.select('commodity','unit','source_page',F.lit(y).alias('year_end'),F.col(f'quantity_{y}').cast('long').alias('quantity'),F.col(f'value_{y}').alias('value_raw'),F.when(F.col(f'value_{y}')!='nfp',F.col(f'value_{y}').cast('long')).alias('value_aud')))
s=parts[0].unionByName(parts[1]); assert s.count()==2*m.count()
assert s.filter(F.col('quantity').isNull() | (F.col('quantity')<0) | ((F.col('value_raw')!='nfp') & F.col('value_aud').isNull()) | (F.col('value_aud')<0)).count()==0
s.write.format('delta').mode('overwrite').saveAsTable(f'{c}.silver.mining')
k=spark.table(f'{c}.bronze.kev').select('cveID','vendorProject','product','dateAdded','dueDate','knownRansomwareCampaignUse').withColumn('dateAdded',F.to_date('dateAdded')).withColumn('dueDate',F.to_date('dueDate'))
assert k.count()==k.select('cveID').distinct().count()
assert k.filter(F.col('cveID').isNull() | ~F.col('cveID').rlike(r'^CVE-[0-9]{4}-[0-9]{4,}$') | F.col('dateAdded').isNull() | F.col('dueDate').isNull() | (F.col('dueDate')<F.col('dateAdded')) | F.col('knownRansomwareCampaignUse').isNull() | ~F.col('knownRansomwareCampaignUse').isin('Known','Unknown')).count()==0
k.write.format('delta').mode('overwrite').saveAsTable(f'{c}.silver.kev')
# COMMAND ----------
q=f'''WITH paired AS (SELECT a.commodity,a.unit,a.quantity quantity_2024,b.quantity quantity_2025,a.value_aud sales_2024,b.value_aud sales_2025,
100.0*try_divide(b.quantity-a.quantity,a.quantity) quantity_change_pct,
100.0*try_divide(b.value_aud-a.value_aud,a.value_aud) sales_change_pct
FROM {c}.silver.mining a JOIN {c}.silver.mining b ON a.commodity=b.commodity AND a.unit=b.unit WHERE a.year_end=2024 AND b.year_end=2025)
SELECT *, CASE WHEN abs(quantity_change_pct)>=20 OR abs(sales_change_pct)>=20 THEN 1 ELSE 0 END review_flag FROM paired'''
spark.sql(q).write.format('delta').mode('overwrite').saveAsTable(f'{c}.gold.variance')
spark.sql(f'SELECT vendorProject AS vendor, count(*) AS kev_count FROM {c}.silver.kev GROUP BY vendorProject').write.format('delta').mode('overwrite').saveAsTable(f'{c}.gold.kev_vendor')
spark.sql(f"SELECT date_trunc('month',dateAdded) AS month_added, knownRansomwareCampaignUse, count(*) AS kev_count FROM {c}.silver.kev GROUP BY 1,2").write.format('delta').mode('overwrite').saveAsTable(f'{c}.gold.kev_monthly')
display(spark.table(f'{c}.gold.variance'))
display(spark.table(f'{c}.gold.kev_vendor').orderBy(F.desc('kev_count')))
# COMMAND ----------
for t in ['bronze.mining','bronze.kev','silver.mining','silver.kev','gold.variance','gold.kev_vendor','gold.kev_monthly']:
    print(t,spark.table(f'{c}.{t}').count())
    display(spark.sql(f'DESCRIBE HISTORY {c}.{t}'))
