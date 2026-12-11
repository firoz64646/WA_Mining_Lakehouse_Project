# Databricks notebook source
# Optional deployment; not executed in the local test environment.
import re
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType

# COMMAND ----------
dbutils.widgets.text('catalog', 'main')
dbutils.widgets.text('schema', 'mining_portfolio')
dbutils.widgets.text('input_path', '/Volumes/main/mining_portfolio/input/demo')
catalog, schema, path = [dbutils.widgets.get(x) for x in ('catalog','schema','input_path')]
for identifier in (catalog,schema):
    assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',identifier), 'Invalid identifier'
assert path.startswith('/Volumes/'), 'Use approved UC volume'

# COMMAND ----------
# Explicit column ordering matches exported local tables. Read as strings first to detect invalid casts.
S=StringType(); I=IntegerType(); D=DoubleType()
specs={
 'assets':('silver','asset_id', [S,S,S,S,I,I,I,I]),
 'findings':('silver','finding_id',[S,S,S,S,S]),
 'events':('silver','event_id',[S,S,S,S,S,S]),
 'kev':('silver','cveID',[S,S,S,S,S,S]),
 'commodity':('silver','commodity',[S,S,I,S]),
 'commodity_summary':('gold','commodity',[S,S,I,D]),
 'risk_queue':('gold','finding_id',[S,S,S,S,S,S,S,S,S,I,I,S,S]),
 'alert_summary':('gold',None,[S,S,I]),
 'alerts':('gold',None,[S,S,S,S,S,I]),
}
# COMMAND ----------
for name,(layer,key,types) in specs.items():
    raw=spark.read.option('header',True).option('mode','FAILFAST').csv(f'{path}/{name}.csv')
    assert len(raw.columns)==len(types), f'Unexpected schema: {name}'
    df=raw.select(*[F.col(c).cast(t).alias(c) for c,t in zip(raw.columns,types)])
    for c,t in zip(raw.columns,types):
        if not isinstance(t,StringType):
            assert raw.filter(F.col(c).isNotNull() & F.col(c).cast(t).isNull()).limit(1).count()==0, f'Bad numeric value: {c}'
    if key:
        assert df.filter(F.col(key).isNull()).limit(1).count()==0
        assert df.groupBy(key).count().filter('count > 1').limit(1).count()==0
    target=f'{catalog}.{schema}.demo_{layer}_{name}'
    df.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable(target)
    print(target, df.count())
