"""اكتب هنا: اختيار الرسمة وبناؤها.

المطلوب:
- numeric_columns / label_columns: تفصل الأعمدة الرقمية عن غيرها.
- is_date_column: ترجع True لو العمود datetime64 أو فيه datetime.date
  (psycopg بيرجع التواريخ date objects، وpandas بيسيبها object dtype).
- chart_columns: ترجع (x, y) أو (None, None) لو الصفوف أقل من 2 أو أكبر من 40
  أو مفيش عمود رقمي أو مفيش عمود نصي.
- build_chart: px.line لو x تاريخ، وإلا px.bar مع text_auto.

قاعدة مهمة: رسمة غلط أسوأ من مفيش رسمة. لو الشكل مش مناسب، الجدول هو الإجابة.
"""
