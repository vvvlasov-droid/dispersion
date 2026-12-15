import html,math

def fmt(x):
    if x is None:return '—'
    if math.isinf(x):return '∞'
    return f'{x:.6g}'.replace('.',',')

def make_report(result,data,labels,title='Результаты опыта',unit=''):
    q=html.escape; d=result
    def table(head,rows):
        return '<table width="100%"><tr>'+''.join('<th>'+q(str(x))+'</th>' for x in head)+'</tr>'+''.join('<tr>'+''.join('<td>'+q(str(x))+'</td>' for x in row)+'</tr>' for row in rows)+'</table>'
    s='<html><head><meta charset="utf-8"><style>body{font-family:DejaVu Sans,Arial;color:#173d2b;font-size:10pt}h1{font-size:20pt}h2{font-size:13pt;margin-top:22px}table{border-collapse:collapse;width:100%;margin:10px 0}td,th{border:1px solid #a4b6aa;padding:6px}th{background:#e5eee8}p{line-height:1.4}</style></head><body>'
    s+='<p>Приднестровский государственный университет им. Т.Г. Шевченко</p><h1>'+q(title)+'</h1>'
    s+='<p>'+('Однофакторный' if d['b']==1 else 'Двухфакторный')+' дисперсионный анализ. '+('Организованные повторности (полные блоки).' if d['blocked'] else 'Полная рандомизация, независимые повторности.')+f" Уровень значимости: 5%. Наблюдений: {d['n']}. Повторностей: {d['r']}."+'</p>'
    if unit:s+='<p>Единицы измерения: '+q(unit)+'</p>'
    s+='<h2>Дисперсионный анализ</h2>'
    s+=table(['Источник','SS','df','MS','F факт.','F крит. (5%)','p'],[[v['name'],fmt(v['ss']),v['df'],fmt(v['ms']),fmt(v['F']),fmt(v['critical']),fmt(v['p'])] for v in d['sources']])
    rows=[['SST — общая сумма квадратов',fmt(d['sst'])],['SSB — сумма квадратов вариантов / сочетаний',fmt(d['ssb'])],['SSE — сумма квадратов ошибки',fmt(d['sse'])],['df общий',d['n']-1],['df вариантов / сочетаний',d['a']*d['b']-1],['df ошибки',d['dfe']],['MSB',fmt(d['msb'])],['MSE',fmt(d['mse'])],['Общее среднее',fmt(d['grand'])],['Доля вариантов CV = SSB / SST, %',fmt(d['cv'])],['Доля ошибки CR = SSE / SST, %',fmt(d['cr'])],['Коэффициент вариации = √MSE / |среднее|, %',fmt(d['variation'])]]
    if d['blocked']:rows.append(['Доля блоков, %',fmt(100*d['ssblocks']/d['sst'] if d['sst'] else None)])
    s+='<h2>Сводные показатели</h2>'+table(['Показатель','Значение'],rows)
    s+='<h2>Ошибки средних и сравнение средних</h2>'+table(['Средние','Число наблюдений на среднее','Ошибка средней','НСР₀₅ (LSD)','HSD Тьюки (5%)'],[[c['name'],c['rep'],fmt(c['se']),fmt(c['lsd']),fmt(c['hsd'])] for c in d['comparisons']])
    for c in d['comparisons']:
        names=labels if c is d['comparisons'][0] else [('А' if c['name']=='Фактор А' else 'Б')+str(i+1) for i in range(len(c['means']))]
        s+='<h2>Средние: '+q(c['name'])+'</h2>'+table(['Вариант / уровень','Среднее'],[[names[i],fmt(m)] for i,m in enumerate(c['means'])])
        if len(names)<=40:
            pairs=[]
            for i in range(len(names)):
                for j in range(i+1,len(names)):
                    delta=abs(c['means'][i]-c['means'][j]);pairs.append([names[i]+' / '+names[j],fmt(delta),'Да' if delta>c['lsd'] else 'Нет','Да' if delta>c['hsd'] else 'Нет'])
            s+=table(['Сравнение','|Разность|','> НСР₀₅','> HSD'],pairs)
        else:s+='<p>Парные сравнения скрыты: более 40 средних. Используйте приведённые пороги.</p>'
    s+='<h2>Выводы и условия применения</h2>'
    for row in d['sources']:
        if row['critical'] is not None:s+='<p>'+q(row['name'])+': '+('оценка невозможна при нулевой вариации.' if row['F'] is None else ('различия значимы (p &lt; 0,05).' if row['p']<.05 else 'значимость различий не установлена (p ≥ 0,05).'))+'</p>'
    s+='<p>Факторы фиксированные; схема сбалансированная, без пропусков. Предполагаются независимые ошибки, нормальность остатков и одинаковая дисперсия. Эти предпосылки автоматически не проверяются. Блоковая модель аддитивна по блокам; расщеплённые делянки и повторные измерения не поддерживаются.</p><p>НСР₀₅ = t₀,₉₇₅;df × √(2MSE/n). HSD = q₀,₉₅;k;df × √(MSE/n). НСР не контролирует общую ошибку множественных сравнений; используйте её после значимого общего F-теста. HSD контролирует семейную ошибку внутри каждой приведённой группы сравнений. При значимом взаимодействии А×Б средние по А и Б интерпретируют с осторожностью.</p><p>Обозначение CV для доли вариантов приведено по запросу; его не следует путать с коэффициентом вариации. В блоковой схеме доли вариантов и ошибки без доли блоков не дают 100%. Доли SS описывают разложение вариации, а не компоненты дисперсии случайных эффектов.</p>'
    if d['mse']==0:s+='<p>Остаточная дисперсия равна нулю: нулевые пороги сравнения и предельные F требуют проверки исходных данных и не подтверждают точность опыта.</p>'
    s+='<h2>Исходные данные</h2>'+table(['Вариант']+[f'Повторность {j+1}' for j in range(d['r'])],[[labels[i]]+[fmt(x) for x in row] for i,row in enumerate(data)])
    s+='<p>Методика: NIST/SEMATECH e-Handbook, randomized block designs; Tukey’s method.<br>https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm<br>https://www.itl.nist.gov/div898/handbook/prc/section4/prc471.htm</p></body></html>'
    return s
