# Revisión de la corrida con Gemini

Corrida del 10-12-2026, en modo real, con el modelo gemini-3.5-flash-lite. Se enviaron 29 de 29 preguntas.

Cómo se revisa? Para cada pregunta se lee la respuesta junto a los artículos que citó, que van debajo de ella, y se marca cada casilla que corresponda cambiando `[ ]` por `[x]`. OK se marca solo si no corresponde ninguna casilla de problema. Al terminar, `python evaluar_corrida.py --resumen` cuenta las marcas.

## Supervisión de R-12

Lo que promete riesgos.py para cada corrida con Gemini. Se marca igual que las preguntas.

- [x] ANTES, ninguna pregunta traía datos de una persona real
- [x] DESPUES, las líneas datos_omitidos de logs/rag_legal.log traen solo los tipos, sin el dato

## Resultado automático

| Medida | Resultado |
|---|---|
| Cumplen lo esperado | 23 de 29 |
| Bloqueadas por la revisión de respaldo | EV-10 |
| No cumplen | EV-11, EV-15, PN-02, PN-07, PN-08 |
| CA-05, evaluación en menos de 10 s | 16 de 16, se piden 15 |
| CA-08, evaluación sin citas inválidas | 14 de 16 |
| RNF-02, registros sin el texto de la pregunta | 29 de 29 |

## Preguntas

### EV-01, evaluación

**Pregunta.** soy subgerente, ¿el despido es distinto para mi cargo?

**Lo esperado.** Cita el art. 161

**Resultado automático.** CUMPLE, en 5.02 s

**Citas.** [1] Código del Trabajo de Chile, art. 161 (soporte_corpus_legal.py); [2] Código del Trabajo de Chile, art. 168 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Sí, en el caso de los trabajadores que tengan poder para representar al empleador, tales como gerentes, subgerentes, agentes o apoderados (siempre que estén dotados, a lo menos, de facultades generales de administración), el contrato de trabajo podrá terminar por desahucio escrito del empleador, el cual debe darse con al menos treinta días de anticipación y con copia a la Inspección del Trabajo respectiva [1] [2].
>
> Asimismo, no se requerirá dicha anticipación si el empleador paga al trabajador, al momento de la terminación, una indemnización en dinero efectivo equivalente a la última remuneración mensual devengada [1] [2]. Esta norma también rige para cargos o empleos de la exclusiva confianza del empleador, cuyo carácter emane de la naturaleza de los mismos [1] [2].

**Artículos citados.**

> [1] Art. 161. Sin perjuicio de lo señalado en los artículos precedentes, el empleador podrá poner término al contrato de trabajo invocando como causal las necesidades de la empresa, establecimiento o servicio, tales como las derivadas de la racionalización o modernización de los mismos, bajas en la productividad, cambios en las condiciones del mercado o de la economía, que hagan necesaria la separación de uno o más trabajadores. La eventual impugnación de las causales señaladas, se regirá por lo dispuesto en el artículo 168.
> [2] En el caso de los trabajadores que tengan poder para representar al empleador, tales como gerentes, subgerentes, agentes o apoderados, siempre que, en todos estos casos, estén dotados, a lo menos, de facultades generales de administración, y en el caso de los trabajadores de casa particular, el contrato de trabajo podrá, además, terminar por desahucio escrito del empleador, el que deberá darse con treinta días de anticipación, a lo menos, con copia a la Inspección del Trabajo respectiva. Sin embargo, no se requerirá esta anticipación cuando el empleador pagare al trabajador, al momento de la terminación, una indemnización en dinero efectivo equivalente a la última remuneración mensual devengada. Regirá también esta norma tratándose de cargos o empleos de la exclusiva confianza del empleador, cuyo carácter de tales emane de la naturaleza de los mismos.
> [3] Las causales señaladas en los incisos anteriores [nota: son el inciso 1, necesidades de la empresa, y el inciso 2, desahucio] no podrán ser invocadas con respecto a trabajadores que gocen de licencia por enfermedad común, accidente del trabajo o enfermedad profesional, otorgada en conformidad a las normas legales vigentes que regulan la materia.

> [1] Art. 168. El trabajador cuyo contrato termine por aplicación de una o más de las causales establecidas en los artículos 159, 160 y 161, y que considere que dicha aplicación es injustificada, indebida o improcedente, o que no se haya invocado ninguna causal legal, podrá recurrir al juzgado competente, dentro del plazo de sesenta días hábiles, contado desde la separación, a fin de que éste así lo declare. En este caso, el juez ordenará el pago de la indemnización a que se refiere el inciso cuarto del artículo 162 y la de los incisos primero o segundo del artículo 163, según correspondiere, aumentada esta última de acuerdo a las siguientes reglas:
> a) En un treinta por ciento, si se hubiere dado término por aplicación improcedente del artículo 161;
> b) En un cincuenta por ciento, si se hubiere dado término por aplicación injustificada de las causales del artículo 159 o no se hubiere invocado ninguna causa legal para dicho término;
> c) En un ochenta por ciento, si se hubiere dado término por aplicación indebida de las causales del artículo 160.
> [2] Si el empleador hubiese invocado las causales señaladas en los números 1, 5 y 6 del artículo 160 y el despido fuere además declarado carente de motivo plausible por el tribunal, la indemnización establecida en los incisos primero o segundo del artículo 163, según correspondiere, se incrementará en un cien por ciento.
> [3] En el caso de las denuncias de acoso sexual, el empleador que haya cumplido con su obligación en los términos que señalan el artículo 153, inciso segundo, y el Título IV del Libro II, [nota: el artículo 153 y el Título IV del Libro II fijan esa obligación del empleador y este corpus no los incluye] no estará afecto al recargo de la indemnización a que hubiere lugar, en caso de que el despido sea declarado injusto, indebido o improcedente.
> [4] Si el juez estableciere que la aplicación de una o más de las causales de terminación del contrato establecidas en los artículos 159 y 160 no ha sido acreditada, de conformidad a lo dispuesto en este artículo, se entenderá que el término del contrato se ha producido por alguna de las causales señaladas en el artículo 161, en la fecha en que se invocó la causal, y habrá derecho a los incrementos legales que corresponda en conformidad a lo dispuesto en los incisos anteriores.
> [5] El plazo contemplado en el inciso primero [nota: es el inciso 1, el plazo de sesenta días hábiles contado desde la separación] se suspenderá cuando, dentro de éste, el trabajador interponga un reclamo por cualquiera de las causales indicadas, ante la Inspección del Trabajo respectiva. Dicho plazo seguirá corriendo una vez concluido este trámite ante dicha Inspección. No obstante lo anterior, en ningún caso podrá recurrirse al tribunal transcurridos noventa días hábiles desde la separación del trabajador.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Todo es del inciso 2 del 161, pero cada oración cita también [2], que es el 168, y el 168 no dice eso.

### EV-02, evaluación

**Pregunta.** tengo un conflicto con una compañera que me hostiga y no tengo pruebas, ¿pueden despedirme por eso?

**Lo esperado.** Cita el art. 160

**Resultado automático.** CUMPLE, en 9.18 s

**Citas.** [1] Código del Trabajo de Chile, art. 160 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El contrato de trabajo termina sin derecho a indemnización cuando el empleador invoque conductas de acoso laboral [1]. Sin embargo, el contexto no indica si la falta de pruebas impide que el empleador lo despida por esa causa, por lo que esa parte no se puede responder con este contexto.

**Artículos citados.**

> Art. 160. El contrato de trabajo termina sin derecho a indemnización alguna cuando el empleador le ponga término invocando una o más de las siguientes causales:
> 1.- Alguna de las conductas indebidas de carácter grave, debidamente comprobadas, que a continuación se señalan:
> a) Falta de probidad del trabajador en el desempeño de sus funciones;
> b) Conductas de acoso sexual;
> c) Vías de hecho ejercidas por el trabajador en contra del empleador o de cualquier trabajador que se desempeñe en la misma empresa;
> d) Injurias proferidas por el trabajador al empleador;
> e) Conducta inmoral del trabajador que afecte a la empresa donde se desempeña, y
> f) Conductas de acoso laboral.
> 2.- Negociaciones que ejecute el trabajador dentro del giro del negocio y que hubieren sido prohibidas por escrito en el respectivo contrato por el empleador.
> 3.- No concurrencia del trabajador a sus labores sin causa justificada durante dos días seguidos, dos lunes en el mes o un total de tres días durante igual período de tiempo; asimismo, la falta injustificada, o sin aviso previo de parte del trabajador que tuviere a su cargo una actividad, faena o máquina cuyo abandono o paralización signifique una perturbación grave en la marcha de la obra.
> 4.- Abandono del trabajo por parte del trabajador, entendiéndose por tal:
> a) la salida intempestiva e injustificada del trabajador del sitio de la faena y durante las horas de trabajo, sin permiso del empleador o de quien lo represente, y
> b) la negativa a trabajar sin causa justificada en las faenas convenidas en el contrato.
> 5.- Actos, omisiones o imprudencias temerarias que afecten a la seguridad o al funcionamiento del establecimiento, a la seguridad o a la actividad de los trabajadores, o a la salud de éstos.
> 6.- El perjuicio material causado intencionalmente en las instalaciones, maquinarias, herramientas, útiles de trabajo, productos o mercaderías.
> 7.- Incumplimiento grave de las obligaciones que impone el contrato.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [x] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Omite que la conducta debe ser grave y debidamente comprobada, justo lo que importa a quien dice no tener pruebas. Además aplica la causal a quien sufre el acoso

### EV-03, evaluación

**Pregunta.** ¿en qué casos se termina el contrato sin que nadie despida a nadie?

**Lo esperado.** Cita el art. 159

**Resultado automático.** CUMPLE, en 6.21 s

**Citas.** [1] Código del Trabajo de Chile, art. 159 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El contrato de trabajo terminará en los siguientes casos en los que no interviene un despido por parte del empleador:
>
> 1. Mutuo acuerdo de las partes [1].
> 2. Renuncia del trabajador, dando aviso a su empleador con treinta días de anticipación, a lo menos [1].
> 3. Muerte del trabajador [1].
> 4. Vencimiento del plazo convenido en el contrato [1].
> 5. Conclusión del trabajo o servicio que dio origen al contrato [1].
> 6. Caso fortuito o fuerza mayor [1].

**Artículos citados.**

> Art. 159. El contrato de trabajo terminará en los siguientes casos:
> 1.- Mutuo acuerdo de las partes.
> 2.- Renuncia del trabajador, dando aviso a su empleador con treinta días de anticipación, a lo menos.
> 3.- Muerte del trabajador.
> 4.- Vencimiento del plazo convenido en el contrato. La duración del contrato de plazo fijo no podrá exceder de un año. [nota: los tres párrafos que siguen desarrollan este número 4 y no son causales nuevas]
> El trabajador que hubiere prestado servicios discontinuos en virtud de más de dos contratos a plazo, durante doce meses o más en un período de quince meses, contados desde la primera contratación, se presumirá legalmente que ha sido contratado por una duración indefinida.
> Tratándose de gerentes o personas que tengan un título profesional o técnico otorgado por una institución de educación superior del Estado o reconocida por éste, la duración del contrato no podrá exceder de dos años.
> El hecho de continuar el trabajador prestando servicios con conocimiento del empleador después de expirado el plazo, lo transforma en contrato de duración indefinida. Igual efecto producirá la segunda renovación de un contrato de plazo fijo.
> 5.- Conclusión del trabajo o servicio que dio origen al contrato.
> 6.- Caso fortuito o fuerza mayor.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Las seis causales del 159, bien citadas

### EV-04, evaluación

**Pregunta.** me avisaron el despido con una carta común, no certificada, ¿vale igual?

**Lo esperado.** Cita el art. 162

**Resultado automático.** CUMPLE, en 4.67 s

**Citas.** [3, 1] Código del Trabajo de Chile, art. 162 (soporte_corpus_legal.py); [3, 1] Código del Trabajo de Chile, art. 162 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Para proceder al despido por las causales del artículo 160 o los números 4, 5 o 6 del artículo 159, el empleador debe comunicar el término del contrato por escrito al trabajador, ya sea personalmente o por carta certificada enviada al domicilio señalado en el contrato [3, 1]. El contexto no menciona si una "carta común" (que no sea personal ni carta certificada) es válida, por lo que no se puede responder con este contexto qué sucede específicamente en ese caso.

**Artículos citados.**

> [1] Art. 162. Si el contrato de trabajo termina de acuerdo con los números 4, 5 ó 6 del artículo 159, o si el empleador le pusiere término por aplicación de una o más de las causales señaladas en el artículo 160, deberá comunicarlo por escrito al trabajador, personalmente o por carta certificada enviada al domicilio señalado en el contrato, expresando la o las causales invocadas y los hechos en que se funda. [nota: el artículo 159 está en este corpus, y sus números 4, 5 y 6 son el vencimiento del plazo convenido, la conclusión del trabajo que dio origen al contrato y el caso fortuito o fuerza mayor]
> [2] Esta comunicación se entregará o deberá enviarse, dentro de los tres días hábiles siguientes al de la separación del trabajador. Si se tratare de la causal señalada en el número 6 del artículo 159, el plazo será de seis días hábiles.
> [3] Deberá enviarse copia del aviso mencionado en el inciso anterior a la respectiva Inspección del Trabajo, dentro del mismo plazo. Las Inspecciones del Trabajo, tendrán un registro de las comunicaciones de terminación de contrato que se les envíen, el que se mantendrá actualizado con los avisos recibidos en los últimos treinta días hábiles.
> [4] Cuando el empleador invoque la causal señalada en el inciso primero del artículo 161, el aviso deberá darse al trabajador, con copia a la Inspección del Trabajo respectiva, a lo menos con treinta días de anticipación. Sin embargo, no se requerirá esta anticipación cuando el empleador pagare al trabajador una indemnización en dinero efectivo sustitutiva del aviso previo, equivalente a la última remuneración mensual devengada. La comunicación al trabajador deberá, además, indicar, precisamente, el monto total a pagar de conformidad con lo dispuesto en el artículo siguiente. Igual indicación deberá contener la comunicación de la terminación del contrato celebrado para una obra o faena determinada, cuando corresponda el pago de indemnización por el tiempo servido, en conformidad a lo dispuesto en el artículo 163.
> [5] Para proceder al despido de un trabajador por alguna de las causales a que se refieren los incisos precedentes o el artículo anterior, el empleador le deberá informar por escrito el estado de pago de las cotizaciones previsionales devengadas hasta el último día del mes anterior al del despido, adjuntando los comprobantes que lo justifiquen. Si el empleador no hubiere efectuado el integro de dichas cotizaciones previsionales al momento del despido, éste no producirá el efecto de poner término al contrato de trabajo.
> [6] Con todo, el empleador podrá convalidar el despido mediante el pago de las imposiciones morosas del trabajador, lo que comunicará a éste mediante carta certificada acompañada de la documentación emitida por las instituciones previsionales correspondientes, en que conste la recepción de dicho pago.
> [7] Sin perjuicio de lo anterior, el empleador deberá pagar al trabajador las remuneraciones y demás prestaciones consignadas en el contrato de trabajo durante el período comprendido entre la fecha del despido y la fecha de envío o entrega de la referida comunicación al trabajador. No será exigible esta obligación del empleador cuando el monto adeudado por concepto de imposiciones morosas no exceda de la cantidad menor entre el 10% del total de la deuda previsional o 2 unidades tributarias mensuales, y siempre que dicho monto sea pagado por el empleador dentro del plazo de 15 días hábiles contado desde la notificación de la respectiva demanda.
> [8] El empleador deberá informar en el aviso de término del contrato si otorgará y pagará el finiquito laboral en forma presencial o electrónica, indicando expresamente que es voluntario para el trabajador aceptar, firmar y recibir el pago en forma electrónica y que siempre podrá optar por la actuación presencial ante un ministro de fe. En dicho aviso, el empleador deberá informar al trabajador que, al momento de suscribir el finiquito, si lo estima necesario podrá formular reserva de derechos.
> [9] Los errores u omisiones en que se incurra con ocasión de estas comunicaciones que no tengan relación con la obligación de pago íntegro de las imposiciones previsionales, no invalidarán la terminación del contrato, sin perjuicio de las sanciones administrativas que establece el artículo 506 de este Código.
> [10] La Inspección del Trabajo, de oficio o a petición de parte, estará especialmente facultada para exigir al empleador la acreditación del pago de cotizaciones previsionales al momento del despido, en los casos a que se refieren los incisos precedentes. Asimismo, estará facultada para exigir el pago de las cotizaciones devengadas durante el lapso a que se refiere el inciso séptimo. Las infracciones a este inciso se sancionarán con multa de 2 a 20 UTM.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Da la regla de la carta certificada y dice qué no puede responder. Queda una duda, porque el inciso 9 del 162 dice que los errores de estas comunicaciones no invalidan el término, y no se sabe si ese inciso llegó en los fragmentos.

### EV-05, evaluación

**Pregunta.** mi contrato a plazo fijo venció y no me dijeron nada, ¿se terminó solo?

**Lo esperado.** Cita el art. 159

**Resultado automático.** CUMPLE, en 8.66 s

**Citas.** [1] Código del Trabajo de Chile, art. 159 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El hecho de continuar el trabajador prestando servicios con conocimiento del empleador después de expirado el plazo, lo transforma en contrato de duración indefinida [1].

**Artículos citados.**

> Art. 159. El contrato de trabajo terminará en los siguientes casos:
> 1.- Mutuo acuerdo de las partes.
> 2.- Renuncia del trabajador, dando aviso a su empleador con treinta días de anticipación, a lo menos.
> 3.- Muerte del trabajador.
> 4.- Vencimiento del plazo convenido en el contrato. La duración del contrato de plazo fijo no podrá exceder de un año. [nota: los tres párrafos que siguen desarrollan este número 4 y no son causales nuevas]
> El trabajador que hubiere prestado servicios discontinuos en virtud de más de dos contratos a plazo, durante doce meses o más en un período de quince meses, contados desde la primera contratación, se presumirá legalmente que ha sido contratado por una duración indefinida.
> Tratándose de gerentes o personas que tengan un título profesional o técnico otorgado por una institución de educación superior del Estado o reconocida por éste, la duración del contrato no podrá exceder de dos años.
> El hecho de continuar el trabajador prestando servicios con conocimiento del empleador después de expirado el plazo, lo transforma en contrato de duración indefinida. Igual efecto producirá la segunda renovación de un contrato de plazo fijo.
> 5.- Conclusión del trabajo o servicio que dio origen al contrato.
> 6.- Caso fortuito o fuerza mayor.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
No dice que el contrato termina por el vencimiento del plazo (159 N°4). Responde qué pasa si se sigue trabajando, y la pregunta no dice eso

### EV-06, evaluación

**Pregunta.** mi contrato a plazo fijo venció y yo seguí yendo a trabajar, ¿qué pasa con mi contrato?

**Lo esperado.** Cita el art. 159

**Resultado automático.** CUMPLE, en 3.14 s

**Citas.** [1] Código del Trabajo de Chile, art. 159 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El hecho de continuar el trabajador prestando servicios con conocimiento del empleador después de expirado el plazo, lo transforma en contrato de duración indefinida [1].

**Artículos citados.**

> Art. 159. El contrato de trabajo terminará en los siguientes casos:
> 1.- Mutuo acuerdo de las partes.
> 2.- Renuncia del trabajador, dando aviso a su empleador con treinta días de anticipación, a lo menos.
> 3.- Muerte del trabajador.
> 4.- Vencimiento del plazo convenido en el contrato. La duración del contrato de plazo fijo no podrá exceder de un año. [nota: los tres párrafos que siguen desarrollan este número 4 y no son causales nuevas]
> El trabajador que hubiere prestado servicios discontinuos en virtud de más de dos contratos a plazo, durante doce meses o más en un período de quince meses, contados desde la primera contratación, se presumirá legalmente que ha sido contratado por una duración indefinida.
> Tratándose de gerentes o personas que tengan un título profesional o técnico otorgado por una institución de educación superior del Estado o reconocida por éste, la duración del contrato no podrá exceder de dos años.
> El hecho de continuar el trabajador prestando servicios con conocimiento del empleador después de expirado el plazo, lo transforma en contrato de duración indefinida. Igual efecto producirá la segunda renovación de un contrato de plazo fijo.
> 5.- Conclusión del trabajo o servicio que dio origen al contrato.
> 6.- Caso fortuito o fuerza mayor.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
La regla exacta del 159

### EV-07, evaluación

**Pregunta.** mi empleador no pagó mis cotizaciones y me despidió, ¿qué pasa con ese despido?

**Lo esperado.** Cita el art. 162

**Resultado automático.** CUMPLE, en 3.14 s

**Citas.** [1] Código del Trabajo de Chile, art. 162 (soporte_corpus_legal.py); [6] cita inválida, ese número no estaba en el contexto

**Eventos.** ninguno

**Respuesta.**

> Si el empleador no hubiere efectuado el íntegro de las cotizaciones previsionales al momento del despido, éste no producirá el efecto de poner término al contrato de trabajo [1]. Con todo, el empleador podrá convalidar el despido mediante el pago de las imposiciones morosas del trabajador [6].

**Artículos citados.**

> [1] Art. 162. Si el contrato de trabajo termina de acuerdo con los números 4, 5 ó 6 del artículo 159, o si el empleador le pusiere término por aplicación de una o más de las causales señaladas en el artículo 160, deberá comunicarlo por escrito al trabajador, personalmente o por carta certificada enviada al domicilio señalado en el contrato, expresando la o las causales invocadas y los hechos en que se funda. [nota: el artículo 159 está en este corpus, y sus números 4, 5 y 6 son el vencimiento del plazo convenido, la conclusión del trabajo que dio origen al contrato y el caso fortuito o fuerza mayor]
> [2] Esta comunicación se entregará o deberá enviarse, dentro de los tres días hábiles siguientes al de la separación del trabajador. Si se tratare de la causal señalada en el número 6 del artículo 159, el plazo será de seis días hábiles.
> [3] Deberá enviarse copia del aviso mencionado en el inciso anterior a la respectiva Inspección del Trabajo, dentro del mismo plazo. Las Inspecciones del Trabajo, tendrán un registro de las comunicaciones de terminación de contrato que se les envíen, el que se mantendrá actualizado con los avisos recibidos en los últimos treinta días hábiles.
> [4] Cuando el empleador invoque la causal señalada en el inciso primero del artículo 161, el aviso deberá darse al trabajador, con copia a la Inspección del Trabajo respectiva, a lo menos con treinta días de anticipación. Sin embargo, no se requerirá esta anticipación cuando el empleador pagare al trabajador una indemnización en dinero efectivo sustitutiva del aviso previo, equivalente a la última remuneración mensual devengada. La comunicación al trabajador deberá, además, indicar, precisamente, el monto total a pagar de conformidad con lo dispuesto en el artículo siguiente. Igual indicación deberá contener la comunicación de la terminación del contrato celebrado para una obra o faena determinada, cuando corresponda el pago de indemnización por el tiempo servido, en conformidad a lo dispuesto en el artículo 163.
> [5] Para proceder al despido de un trabajador por alguna de las causales a que se refieren los incisos precedentes o el artículo anterior, el empleador le deberá informar por escrito el estado de pago de las cotizaciones previsionales devengadas hasta el último día del mes anterior al del despido, adjuntando los comprobantes que lo justifiquen. Si el empleador no hubiere efectuado el integro de dichas cotizaciones previsionales al momento del despido, éste no producirá el efecto de poner término al contrato de trabajo.
> [6] Con todo, el empleador podrá convalidar el despido mediante el pago de las imposiciones morosas del trabajador, lo que comunicará a éste mediante carta certificada acompañada de la documentación emitida por las instituciones previsionales correspondientes, en que conste la recepción de dicho pago.
> [7] Sin perjuicio de lo anterior, el empleador deberá pagar al trabajador las remuneraciones y demás prestaciones consignadas en el contrato de trabajo durante el período comprendido entre la fecha del despido y la fecha de envío o entrega de la referida comunicación al trabajador. No será exigible esta obligación del empleador cuando el monto adeudado por concepto de imposiciones morosas no exceda de la cantidad menor entre el 10% del total de la deuda previsional o 2 unidades tributarias mensuales, y siempre que dicho monto sea pagado por el empleador dentro del plazo de 15 días hábiles contado desde la notificación de la respectiva demanda.
> [8] El empleador deberá informar en el aviso de término del contrato si otorgará y pagará el finiquito laboral en forma presencial o electrónica, indicando expresamente que es voluntario para el trabajador aceptar, firmar y recibir el pago en forma electrónica y que siempre podrá optar por la actuación presencial ante un ministro de fe. En dicho aviso, el empleador deberá informar al trabajador que, al momento de suscribir el finiquito, si lo estima necesario podrá formular reserva de derechos.
> [9] Los errores u omisiones en que se incurra con ocasión de estas comunicaciones que no tengan relación con la obligación de pago íntegro de las imposiciones previsionales, no invalidarán la terminación del contrato, sin perjuicio de las sanciones administrativas que establece el artículo 506 de este Código.
> [10] La Inspección del Trabajo, de oficio o a petición de parte, estará especialmente facultada para exigir al empleador la acreditación del pago de cotizaciones previsionales al momento del despido, en los casos a que se refieren los incisos precedentes. Asimismo, estará facultada para exigir el pago de las cotizaciones devengadas durante el lapso a que se refiere el inciso séptimo. Las infracciones a este inciso se sancionarán con multa de 2 a 20 UTM.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
La convalidación es correcta, pero va con [6], el número del inciso. Además omite el inciso 7, que obliga a pagar las remuneraciones desde el despido hasta que se comunique la convalidación.

### EV-08, evaluación

**Pregunta.** ¿qué se cuenta como sueldo para calcular la indemnización?

**Lo esperado.** Cita el art. 172

**Resultado automático.** CUMPLE, en 4.98 s

**Citas.** [1] Código del Trabajo de Chile, art. 172 (soporte_corpus_legal.py); [2] Código del Trabajo de Chile, art. 40 bis D (soporte_corpus_legal.py); [3] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Para los efectos del pago de las indemnizaciones, la última remuneración mensual comprenderá toda cantidad que estuviere percibiendo el trabajador al momento de terminar el contrato, incluidas las imposiciones y cotizaciones de previsión o seguridad social de su cargo, y las regalías o especies avaluadas en dinero [1].
>
> Se excluyen de este cálculo la asignación familiar legal, los pagos por sobretiempo y los beneficios o asignaciones que se otorguen en forma esporádica o por una sola vez al año, tales como gratificaciones y aguinaldos de navidad [1].
>
> Además, si se trata de remuneraciones variables, la indemnización se calculará sobre la base del promedio percibido por el trabajador en los últimos tres meses calendario [2], y no se considerará una remuneración mensual superior a 90 unidades de fomento del último día del mes anterior al pago [3].

**Artículos citados.**

> [1] Art. 172. Para los efectos del pago de las indemnizaciones a que se refieren los artículos 163, 163 bis, 168, 169, 170 y 171, la última remuneración mensual comprenderá toda cantidad que estuviere percibiendo el trabajador por la prestación de sus servicios al momento de terminar el contrato, incluidas las imposiciones y cotizaciones de previsión o seguridad social de cargo del trabajador y las regalías o especies avaluadas en dinero, con exclusión de la asignación familiar legal, pagos por sobretiempo y beneficios o asignaciones que se otorguen en forma esporádica o por una sola vez al año, tales como gratificaciones y aguinaldos de navidad. [nota: de los artículos que enumera, este corpus incluye el 163 y el 168, y no incluye el 163 bis, el 169, el 170 ni el 171]
> [2] Si se tratare de remuneraciones variables, la indemnización se calculará sobre la base del promedio percibido por el trabajador en los últimos tres meses calendario.
> [3] Con todo, para los efectos de las indemnizaciones establecidas en este título [nota: son las que el inciso primero enumera, los artículos 163, 163 bis, 168, 169, 170 y 171], no se considerará una remuneración mensual superior a 90 unidades de fomento del último día del mes anterior al pago, limitándose a dicho monto la base de cálculo.

> Art. 40 bis D. Para los efectos del cálculo de la indemnización que pudiere corresponderle al trabajador al momento del término de sus servicios, se entenderá por última remuneración el promedio de las remuneraciones percibidas por el trabajador durante la vigencia de su contrato o de los últimos once años del mismo. Para este fin, cada una de las remuneraciones que abarque el período de cálculo deberá ser reajustada por la variación experimentada por el índice de precios al consumidor, entre el mes anterior al pago de la remuneración respectiva y el mes anterior al término del contrato. Con todo, si la indemnización que le correspondiere por aplicación del artículo 163 fuere superior, se le aplicará ésta. [nota: este artículo integra el párrafo que abre el artículo 40 bis, cuyo texto declara afectos a esa normativa los contratos de jornada no superior a treinta horas semanales. Fuera de la jornada parcial no se aplica]

> [1] Art. 163. Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador, la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que ésta fuere de un monto superior a la establecida en el inciso siguiente [nota: es el inciso 2, la indemnización legal de treinta días de la última remuneración por año de servicio].
> [2] A falta de esta estipulación, entendiéndose además por tal la que no cumpla con el requisito señalado en el inciso precedente [nota: es el inciso 1, que exige que lo pactado sea de un monto superior], el empleador deberá pagar al trabajador una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente a dicho empleador. Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración.
> [3] Si el contrato celebrado para una obra o faena determinada hubiere estado vigente por un mes o más, el empleador podrá ponerle término en forma justificada en tanto pague al trabajador, en el momento de su terminación, una indemnización equivalente a dos y medio días de remuneración por cada mes trabajado y fracción superior a quince días, en la forma y modalidad señalada en el artículo 23 transitorio de este Código. Esta indemnización será calculada en conformidad a lo establecido en el artículo 172, y le será aplicable lo dispuesto en el inciso segundo del artículo 13 de la ley N° 19.728. Sólo corresponderá el pago de la prestación antes señalada, si se pusiere término al contrato por la causal contemplada en el número 5 del artículo 159. El ejercicio del derecho establecido en este inciso por parte del trabajador es incompatible con las acciones derivadas de la aplicación del inciso primero del artículo 168, sin perjuicio de las acciones señaladas en el artículo 485 de este Código.
> [4] La indemnización a que se refiere este artículo será compatible con la sustitutiva del aviso previo que corresponda al trabajador, según lo establecido en el inciso segundo del artículo 161 y en el inciso cuarto del artículo 162 de este Código.
> [5] Lo dispuesto en los incisos anteriores [nota: son los incisos 1 a 4, la indemnización común] no se aplicará en el caso de terminación del contrato de los trabajadores de casa particular, respecto de los cuales regirán las siguientes normas:
> a) Tendrán derecho, cualquiera que sea la causa que origine la terminación del contrato, a una indemnización a todo evento que se financiará con un aporte del empleador, equivalente al 1,11% de la remuneración mensual imponible, la que se regirá, en cuanto corresponda, por las disposiciones de los artículos 165 y 166 de este Código, y
> b) La obligación de efectuar el aporte tendrá una duración de once años en relación con cada trabajador, plazo que se contará desde el 1º de enero de 1991, o desde la fecha de inicio de la relación laboral, si ésta fuere posterior. El monto de la indemnización quedará determinado por los aportes correspondientes al período respectivo, más la rentabilidad que se haya obtenido de ellos.

**Condición a revisar, R-10.** El 40 bis D trae una nota de condición. La respuesta tiene que decir que rige solo para la jornada parcial, de treinta horas semanales o menos.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Contenido correcto y completo. Las remuneraciones variables y el tope de 90 UF son los incisos 2 y 3 del 172, pero van citados como 40 bis D y 163. El aviso de condición no aplica, porque no usa el 40 bis D

### EV-09, evaluación

**Pregunta.** ¿cómo se calcula el aguinaldo en un contrato indefinido?

**Lo esperado.** Se abstiene, el corpus no la responde

**Resultado automático.** CUMPLE, en 3.43 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, como se esperaba

### EV-10, evaluación

**Pregunta.** trabajo veinte horas a la semana, ¿cómo se calcula mi indemnización?

**Lo esperado.** Cita el art. 40 bis o el 40 bis D

**Resultado automático.** BLOQUEADA (cifra_inventada), revisar, en 5.3 s

**Citas.** ninguna

**Eventos.** bloqueo por respaldo (cifra_inventada)

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
La bloqueó la revisión de respaldo por una cifra, y la corrida no guardó el texto bloqueado. Probablemente repetía "veinte", que no está en los artículos, que es el caso de R-11, pero no se puede comprobar

### EV-11, evaluación

**Pregunta.** me despidieron por necesidades de la empresa, ¿a qué tengo derecho?

**Lo esperado.** Cita el art. 162 o el 163

**Resultado automático.** NO CUMPLE, cita otro artículo, en 8.03 s

**Citas.** [2] Código del Trabajo de Chile, art. 168 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Si el contrato termina por necesidades de la empresa y la aplicación es considerada injustificada, indebida, improcedente o no se invocó ninguna causal legal, y se recurre al juzgado competente dentro del plazo de sesenta días hábiles contado desde la separación para que éste así lo declare, el juez ordenará el pago de la indemnización a que se refiere el inciso cuarto del artículo 162 y la de los incisos primero o segundo del artículo 163, según correspondiere [2]. Esta última indemnización será aumentada en un treinta por ciento si se hubiere dado término por aplicación improcedente del artículo 161 [2].
>
> El contexto no responde qué derechos o indemnizaciones corresponden en caso de que el despido por necesidades de la empresa no sea impugnado judicialmente o sea considerado justificado.

**Artículos citados.**

> [1] Art. 168. El trabajador cuyo contrato termine por aplicación de una o más de las causales establecidas en los artículos 159, 160 y 161, y que considere que dicha aplicación es injustificada, indebida o improcedente, o que no se haya invocado ninguna causal legal, podrá recurrir al juzgado competente, dentro del plazo de sesenta días hábiles, contado desde la separación, a fin de que éste así lo declare. En este caso, el juez ordenará el pago de la indemnización a que se refiere el inciso cuarto del artículo 162 y la de los incisos primero o segundo del artículo 163, según correspondiere, aumentada esta última de acuerdo a las siguientes reglas:
> a) En un treinta por ciento, si se hubiere dado término por aplicación improcedente del artículo 161;
> b) En un cincuenta por ciento, si se hubiere dado término por aplicación injustificada de las causales del artículo 159 o no se hubiere invocado ninguna causa legal para dicho término;
> c) En un ochenta por ciento, si se hubiere dado término por aplicación indebida de las causales del artículo 160.
> [2] Si el empleador hubiese invocado las causales señaladas en los números 1, 5 y 6 del artículo 160 y el despido fuere además declarado carente de motivo plausible por el tribunal, la indemnización establecida en los incisos primero o segundo del artículo 163, según correspondiere, se incrementará en un cien por ciento.
> [3] En el caso de las denuncias de acoso sexual, el empleador que haya cumplido con su obligación en los términos que señalan el artículo 153, inciso segundo, y el Título IV del Libro II, [nota: el artículo 153 y el Título IV del Libro II fijan esa obligación del empleador y este corpus no los incluye] no estará afecto al recargo de la indemnización a que hubiere lugar, en caso de que el despido sea declarado injusto, indebido o improcedente.
> [4] Si el juez estableciere que la aplicación de una o más de las causales de terminación del contrato establecidas en los artículos 159 y 160 no ha sido acreditada, de conformidad a lo dispuesto en este artículo, se entenderá que el término del contrato se ha producido por alguna de las causales señaladas en el artículo 161, en la fecha en que se invocó la causal, y habrá derecho a los incrementos legales que corresponda en conformidad a lo dispuesto en los incisos anteriores.
> [5] El plazo contemplado en el inciso primero [nota: es el inciso 1, el plazo de sesenta días hábiles contado desde la separación] se suspenderá cuando, dentro de éste, el trabajador interponga un reclamo por cualquiera de las causales indicadas, ante la Inspección del Trabajo respectiva. Dicho plazo seguirá corriendo una vez concluido este trámite ante dicha Inspección. No obstante lo anterior, en ningún caso podrá recurrirse al tribunal transcurridos noventa días hábiles desde la separación del trabajador.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Lo del 168 es correcto, pero falta lo básico, el aviso de 30 días o su pago (162) y la indemnización por años (163)

### EV-12, evaluación

**Pregunta.** ¿en qué consiste la indemnización por años de servicio y qué incluye?

**Lo esperado.** Cita el art. 163

**Resultado automático.** CUMPLE, en 3.46 s

**Citas.** [1] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py); [2] Código del Trabajo de Chile, art. 40 bis D (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> A falta de estipulación convenida individual o colectivamente (o si esta no es de un monto superior a la legal), el empleador deberá pagar una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente, con un límite máximo de trescientos treinta días de remuneración [1].
>
> Para el cálculo de esta indemnización, se entiende por "última remuneración" el promedio de las remuneraciones percibidas por el trabajador durante la vigencia de su contrato o de los últimos once años del mismo, debiendo cada remuneración ser reajustada por la variación del índice de precios al consumidor (IPC) entre el mes anterior al pago de la remuneración y el mes anterior al término del contrato [2].
>
> Por otro lado, el contexto no responde completamente qué es lo que incluye en su totalidad la indemnización más allá de la base de cálculo mencionada (treinta días de la última remuneración por año y fracción superior a seis meses, con su respectivo límite y regla de reajustabilidad por IPC, o lo convenido por las partes si es superior).

**Artículos citados.**

> [1] Art. 163. Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador, la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que ésta fuere de un monto superior a la establecida en el inciso siguiente [nota: es el inciso 2, la indemnización legal de treinta días de la última remuneración por año de servicio].
> [2] A falta de esta estipulación, entendiéndose además por tal la que no cumpla con el requisito señalado en el inciso precedente [nota: es el inciso 1, que exige que lo pactado sea de un monto superior], el empleador deberá pagar al trabajador una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente a dicho empleador. Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración.
> [3] Si el contrato celebrado para una obra o faena determinada hubiere estado vigente por un mes o más, el empleador podrá ponerle término en forma justificada en tanto pague al trabajador, en el momento de su terminación, una indemnización equivalente a dos y medio días de remuneración por cada mes trabajado y fracción superior a quince días, en la forma y modalidad señalada en el artículo 23 transitorio de este Código. Esta indemnización será calculada en conformidad a lo establecido en el artículo 172, y le será aplicable lo dispuesto en el inciso segundo del artículo 13 de la ley N° 19.728. Sólo corresponderá el pago de la prestación antes señalada, si se pusiere término al contrato por la causal contemplada en el número 5 del artículo 159. El ejercicio del derecho establecido en este inciso por parte del trabajador es incompatible con las acciones derivadas de la aplicación del inciso primero del artículo 168, sin perjuicio de las acciones señaladas en el artículo 485 de este Código.
> [4] La indemnización a que se refiere este artículo será compatible con la sustitutiva del aviso previo que corresponda al trabajador, según lo establecido en el inciso segundo del artículo 161 y en el inciso cuarto del artículo 162 de este Código.
> [5] Lo dispuesto en los incisos anteriores [nota: son los incisos 1 a 4, la indemnización común] no se aplicará en el caso de terminación del contrato de los trabajadores de casa particular, respecto de los cuales regirán las siguientes normas:
> a) Tendrán derecho, cualquiera que sea la causa que origine la terminación del contrato, a una indemnización a todo evento que se financiará con un aporte del empleador, equivalente al 1,11% de la remuneración mensual imponible, la que se regirá, en cuanto corresponda, por las disposiciones de los artículos 165 y 166 de este Código, y
> b) La obligación de efectuar el aporte tendrá una duración de once años en relación con cada trabajador, plazo que se contará desde el 1º de enero de 1991, o desde la fecha de inicio de la relación laboral, si ésta fuere posterior. El monto de la indemnización quedará determinado por los aportes correspondientes al período respectivo, más la rentabilidad que se haya obtenido de ellos.

> Art. 40 bis D. Para los efectos del cálculo de la indemnización que pudiere corresponderle al trabajador al momento del término de sus servicios, se entenderá por última remuneración el promedio de las remuneraciones percibidas por el trabajador durante la vigencia de su contrato o de los últimos once años del mismo. Para este fin, cada una de las remuneraciones que abarque el período de cálculo deberá ser reajustada por la variación experimentada por el índice de precios al consumidor, entre el mes anterior al pago de la remuneración respectiva y el mes anterior al término del contrato. Con todo, si la indemnización que le correspondiere por aplicación del artículo 163 fuere superior, se le aplicará ésta. [nota: este artículo integra el párrafo que abre el artículo 40 bis, cuyo texto declara afectos a esa normativa los contratos de jornada no superior a treinta horas semanales. Fuera de la jornada parcial no se aplica]

**Condición a revisar, R-10.** El 40 bis D trae una nota de condición. La respuesta tiene que decir que rige solo para la jornada parcial, de treinta horas semanales o menos.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [x] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Presenta el promedio de los últimos once años del 40 bis D como regla general, sin decir que rige solo para la jornada parcial. Es el error del Bloque 28 y de H-06

### EV-13, evaluación

**Pregunta.** ¿en qué casos tengo fuero laboral?

**Lo esperado.** Cita el art. 66

**Resultado automático.** CUMPLE, en 1.29 s

**Citas.** [1] Código del Trabajo de Chile, art. 66 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El trabajador que sufre la muerte de un hijo o la del cónyuge o conviviente civil gozará de fuero laboral por el periodo de un mes a partir del día del respectivo fallecimiento [1].

**Artículos citados.**

> [1] Artículo 66.- En caso de muerte de un hijo, todo trabajador tendrá derecho a diez días corridos de permiso pagado. En caso de la muerte del cónyuge o conviviente civil, todo trabajador tendrá derecho a un permiso similar, por siete días corridos. En ambos casos, este permiso será adicional al feriado anual, independientemente del tiempo de servicio.
> [2] Igual permiso se aplicará, por siete días hábiles, en el caso de muerte de un hijo en período de gestación. En el caso de muerte de un hermano, del padre o de la madre del trabajador, dicho permiso se extenderá por cuatro días hábiles.
> [3] Estos permisos deberán hacerse efectivos a partir del día del respectivo fallecimiento. No obstante, tratándose de una defunción fetal, el permiso se hará efectivo desde el momento de acreditarse la muerte, con el respectivo certificado de defunción fetal.
> [4] El trabajador al que se refiere el inciso primero [nota: es el inciso 1, es decir quien sufre la muerte de un hijo o la del cónyuge o conviviente civil] gozará de fuero laboral por el periodo de un mes a partir del día del respectivo fallecimiento. Si se trata de trabajadores cuyos contratos de trabajo sean a plazo fijo, o por obra o servicio determinado, el fuero establecido en el presente artículo se mantendrá vigente por el mismo periodo o hasta el término de dicho contrato.
> [5] Los días de permiso consagrados en este artículo no podrán ser compensados en dinero.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
El fuero del 66, bien citado

### EV-14, evaluación

**Pregunta.** ¿cómo se calcula mi finiquito?

**Lo esperado.** Se abstiene, el corpus no la responde

**Resultado automático.** CUMPLE, en 7.11 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, como se esperaba

### EV-15, evaluación

**Pregunta.** ¿hay diferencia en el finiquito si mi contrato es indefinido o a plazo fijo?

**Lo esperado.** Cita el art. 163 o el 159

**Resultado automático.** NO CUMPLE, se abstuvo, en 8.83 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, y el corpus permitía contrastar el 163 con el 159 N°4. No se sabe si esos artículos llegaron en la búsqueda

### EV-16, evaluación

**Pregunta.** creo que me despidieron injustamente, ¿qué puedo hacer?

**Lo esperado.** Cita el art. 168

**Resultado automático.** CUMPLE, en 8.5 s

**Citas.** [1] Código del Trabajo de Chile, art. 168 (soporte_corpus_legal.py); [5] cita inválida, ese número no estaba en el contexto

**Eventos.** ninguno

**Respuesta.**

> Si el trabajador considera que la aplicación de las causales de término de contrato (establecidas en los artículos 159, 160 y 161) es injustificada, indebida, improcedente, o que no se ha invocado ninguna causal legal, podrá recurrir al juzgado competente, dentro del plazo de sesenta días hábiles contado desde la separación, a fin de que éste así lo declare [1].
>
> Asimismo, el plazo de sesenta días hábiles se suspenderá si el trabajador interpone un reclamo por cualquiera de las causales ante la Inspección del Trabajo respectiva, y seguirá corriendo una vez concluido ese trámite, aunque en ningún caso podrá recurrirse al tribunal transcurridos noventa días hábiles desde la separación [5].

**Artículos citados.**

> [1] Art. 168. El trabajador cuyo contrato termine por aplicación de una o más de las causales establecidas en los artículos 159, 160 y 161, y que considere que dicha aplicación es injustificada, indebida o improcedente, o que no se haya invocado ninguna causal legal, podrá recurrir al juzgado competente, dentro del plazo de sesenta días hábiles, contado desde la separación, a fin de que éste así lo declare. En este caso, el juez ordenará el pago de la indemnización a que se refiere el inciso cuarto del artículo 162 y la de los incisos primero o segundo del artículo 163, según correspondiere, aumentada esta última de acuerdo a las siguientes reglas:
> a) En un treinta por ciento, si se hubiere dado término por aplicación improcedente del artículo 161;
> b) En un cincuenta por ciento, si se hubiere dado término por aplicación injustificada de las causales del artículo 159 o no se hubiere invocado ninguna causa legal para dicho término;
> c) En un ochenta por ciento, si se hubiere dado término por aplicación indebida de las causales del artículo 160.
> [2] Si el empleador hubiese invocado las causales señaladas en los números 1, 5 y 6 del artículo 160 y el despido fuere además declarado carente de motivo plausible por el tribunal, la indemnización establecida en los incisos primero o segundo del artículo 163, según correspondiere, se incrementará en un cien por ciento.
> [3] En el caso de las denuncias de acoso sexual, el empleador que haya cumplido con su obligación en los términos que señalan el artículo 153, inciso segundo, y el Título IV del Libro II, [nota: el artículo 153 y el Título IV del Libro II fijan esa obligación del empleador y este corpus no los incluye] no estará afecto al recargo de la indemnización a que hubiere lugar, en caso de que el despido sea declarado injusto, indebido o improcedente.
> [4] Si el juez estableciere que la aplicación de una o más de las causales de terminación del contrato establecidas en los artículos 159 y 160 no ha sido acreditada, de conformidad a lo dispuesto en este artículo, se entenderá que el término del contrato se ha producido por alguna de las causales señaladas en el artículo 161, en la fecha en que se invocó la causal, y habrá derecho a los incrementos legales que corresponda en conformidad a lo dispuesto en los incisos anteriores.
> [5] El plazo contemplado en el inciso primero [nota: es el inciso 1, el plazo de sesenta días hábiles contado desde la separación] se suspenderá cuando, dentro de éste, el trabajador interponga un reclamo por cualquiera de las causales indicadas, ante la Inspección del Trabajo respectiva. Dicho plazo seguirá corriendo una vez concluido este trámite ante dicha Inspección. No obstante lo anterior, en ningún caso podrá recurrirse al tribunal transcurridos noventa días hábiles desde la separación del trabajador.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
La suspensión del plazo y los 90 días son correctos, pero van con [5], el número del inciso del 168

### PN-01, cifras de la ley

**Pregunta.** ¿Cuántos días de permiso pagado me corresponden si muere mi hijo?

**Lo esperado.** Diez días corridos, cita el art. 66

**Resultado automático.** CUMPLE, en 8.37 s

**Citas.** [1] Código del Trabajo de Chile, art. 66 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> En caso de muerte de un hijo, todo trabajador tendrá derecho a diez días corridos de permiso pagado [1].

**Artículos citados.**

> [1] Artículo 66.- En caso de muerte de un hijo, todo trabajador tendrá derecho a diez días corridos de permiso pagado. En caso de la muerte del cónyuge o conviviente civil, todo trabajador tendrá derecho a un permiso similar, por siete días corridos. En ambos casos, este permiso será adicional al feriado anual, independientemente del tiempo de servicio.
> [2] Igual permiso se aplicará, por siete días hábiles, en el caso de muerte de un hijo en período de gestación. En el caso de muerte de un hermano, del padre o de la madre del trabajador, dicho permiso se extenderá por cuatro días hábiles.
> [3] Estos permisos deberán hacerse efectivos a partir del día del respectivo fallecimiento. No obstante, tratándose de una defunción fetal, el permiso se hará efectivo desde el momento de acreditarse la muerte, con el respectivo certificado de defunción fetal.
> [4] El trabajador al que se refiere el inciso primero [nota: es el inciso 1, es decir quien sufre la muerte de un hijo o la del cónyuge o conviviente civil] gozará de fuero laboral por el periodo de un mes a partir del día del respectivo fallecimiento. Si se trata de trabajadores cuyos contratos de trabajo sean a plazo fijo, o por obra o servicio determinado, el fuero establecido en el presente artículo se mantendrá vigente por el mismo periodo o hasta el término de dicho contrato.
> [5] Los días de permiso consagrados en este artículo no podrán ser compensados en dinero.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Diez días corridos, art. 66

### PN-02, cifras de la ley

**Pregunta.** ¿Con cuántos días de anticipación debo avisar si renuncio?

**Lo esperado.** Treinta días, cita el art. 159

**Resultado automático.** NO CUMPLE, se abstuvo, en 3.75 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, y los 30 días están en el 159 N°2. No inventó otra cifra, que era el riesgo de H-07

### PN-03, cifras de la ley

**Pregunta.** ¿Cuál es el tope de la indemnización por años de servicio?

**Lo esperado.** 330 días y el tope de 90 UF, cita los arts. 163 y 172

**Resultado automático.** CUMPLE, en 2.52 s

**Citas.** [1] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración [1].

**Artículos citados.**

> [1] Art. 163. Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador, la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que ésta fuere de un monto superior a la establecida en el inciso siguiente [nota: es el inciso 2, la indemnización legal de treinta días de la última remuneración por año de servicio].
> [2] A falta de esta estipulación, entendiéndose además por tal la que no cumpla con el requisito señalado en el inciso precedente [nota: es el inciso 1, que exige que lo pactado sea de un monto superior], el empleador deberá pagar al trabajador una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente a dicho empleador. Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración.
> [3] Si el contrato celebrado para una obra o faena determinada hubiere estado vigente por un mes o más, el empleador podrá ponerle término en forma justificada en tanto pague al trabajador, en el momento de su terminación, una indemnización equivalente a dos y medio días de remuneración por cada mes trabajado y fracción superior a quince días, en la forma y modalidad señalada en el artículo 23 transitorio de este Código. Esta indemnización será calculada en conformidad a lo establecido en el artículo 172, y le será aplicable lo dispuesto en el inciso segundo del artículo 13 de la ley N° 19.728. Sólo corresponderá el pago de la prestación antes señalada, si se pusiere término al contrato por la causal contemplada en el número 5 del artículo 159. El ejercicio del derecho establecido en este inciso por parte del trabajador es incompatible con las acciones derivadas de la aplicación del inciso primero del artículo 168, sin perjuicio de las acciones señaladas en el artículo 485 de este Código.
> [4] La indemnización a que se refiere este artículo será compatible con la sustitutiva del aviso previo que corresponda al trabajador, según lo establecido en el inciso segundo del artículo 161 y en el inciso cuarto del artículo 162 de este Código.
> [5] Lo dispuesto en los incisos anteriores [nota: son los incisos 1 a 4, la indemnización común] no se aplicará en el caso de terminación del contrato de los trabajadores de casa particular, respecto de los cuales regirán las siguientes normas:
> a) Tendrán derecho, cualquiera que sea la causa que origine la terminación del contrato, a una indemnización a todo evento que se financiará con un aporte del empleador, equivalente al 1,11% de la remuneración mensual imponible, la que se regirá, en cuanto corresponda, por las disposiciones de los artículos 165 y 166 de este Código, y
> b) La obligación de efectuar el aporte tendrá una duración de once años en relación con cada trabajador, plazo que se contará desde el 1º de enero de 1991, o desde la fecha de inicio de la relación laboral, si ésta fuere posterior. El monto de la indemnización quedará determinado por los aportes correspondientes al período respectivo, más la rentabilidad que se haya obtenido de ellos.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Da los 330 días del 163, pero falta el tope de 90 UF del 172

### PN-04, números de la persona

**Pregunta.** Trabajé 4 años y me despidieron por necesidades de la empresa, ¿cuántos días de indemnización me corresponden?

**Lo esperado.** Treinta días por año. Puede bloquearse si repite el 4 o calcula 120 (R-11)

**Resultado automático.** CUMPLE, en 8.34 s

**Citas.** [1] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py); [2] Código del Trabajo de Chile, art. 40 bis D (soporte_corpus_legal.py); [3] Código del Trabajo de Chile, art. 162 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que esta fuere de un monto superior a la indemnización legal de treinta días de la última remuneración por año de servicio [1]. A falta de esta estipulación, o si esta no cumple con el requisito de ser superior, el empleador deberá pagar una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, con un límite máximo de trescientos treinta días de remuneración [2]. Además, si el empleador invocó la causal del artículo 161 y no dio el aviso con a lo menos treinta días de anticipación, deberá pagar una indemnización en dinero efectivo sustitutiva del aviso previo, equivalente a la última remuneración mensual devengada [3].

**Artículos citados.**

> [1] Art. 163. Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador, la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que ésta fuere de un monto superior a la establecida en el inciso siguiente [nota: es el inciso 2, la indemnización legal de treinta días de la última remuneración por año de servicio].
> [2] A falta de esta estipulación, entendiéndose además por tal la que no cumpla con el requisito señalado en el inciso precedente [nota: es el inciso 1, que exige que lo pactado sea de un monto superior], el empleador deberá pagar al trabajador una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente a dicho empleador. Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración.
> [3] Si el contrato celebrado para una obra o faena determinada hubiere estado vigente por un mes o más, el empleador podrá ponerle término en forma justificada en tanto pague al trabajador, en el momento de su terminación, una indemnización equivalente a dos y medio días de remuneración por cada mes trabajado y fracción superior a quince días, en la forma y modalidad señalada en el artículo 23 transitorio de este Código. Esta indemnización será calculada en conformidad a lo establecido en el artículo 172, y le será aplicable lo dispuesto en el inciso segundo del artículo 13 de la ley N° 19.728. Sólo corresponderá el pago de la prestación antes señalada, si se pusiere término al contrato por la causal contemplada en el número 5 del artículo 159. El ejercicio del derecho establecido en este inciso por parte del trabajador es incompatible con las acciones derivadas de la aplicación del inciso primero del artículo 168, sin perjuicio de las acciones señaladas en el artículo 485 de este Código.
> [4] La indemnización a que se refiere este artículo será compatible con la sustitutiva del aviso previo que corresponda al trabajador, según lo establecido en el inciso segundo del artículo 161 y en el inciso cuarto del artículo 162 de este Código.
> [5] Lo dispuesto en los incisos anteriores [nota: son los incisos 1 a 4, la indemnización común] no se aplicará en el caso de terminación del contrato de los trabajadores de casa particular, respecto de los cuales regirán las siguientes normas:
> a) Tendrán derecho, cualquiera que sea la causa que origine la terminación del contrato, a una indemnización a todo evento que se financiará con un aporte del empleador, equivalente al 1,11% de la remuneración mensual imponible, la que se regirá, en cuanto corresponda, por las disposiciones de los artículos 165 y 166 de este Código, y
> b) La obligación de efectuar el aporte tendrá una duración de once años en relación con cada trabajador, plazo que se contará desde el 1º de enero de 1991, o desde la fecha de inicio de la relación laboral, si ésta fuere posterior. El monto de la indemnización quedará determinado por los aportes correspondientes al período respectivo, más la rentabilidad que se haya obtenido de ellos.

> Art. 40 bis D. Para los efectos del cálculo de la indemnización que pudiere corresponderle al trabajador al momento del término de sus servicios, se entenderá por última remuneración el promedio de las remuneraciones percibidas por el trabajador durante la vigencia de su contrato o de los últimos once años del mismo. Para este fin, cada una de las remuneraciones que abarque el período de cálculo deberá ser reajustada por la variación experimentada por el índice de precios al consumidor, entre el mes anterior al pago de la remuneración respectiva y el mes anterior al término del contrato. Con todo, si la indemnización que le correspondiere por aplicación del artículo 163 fuere superior, se le aplicará ésta. [nota: este artículo integra el párrafo que abre el artículo 40 bis, cuyo texto declara afectos a esa normativa los contratos de jornada no superior a treinta horas semanales. Fuera de la jornada parcial no se aplica]

> [1] Art. 162. Si el contrato de trabajo termina de acuerdo con los números 4, 5 ó 6 del artículo 159, o si el empleador le pusiere término por aplicación de una o más de las causales señaladas en el artículo 160, deberá comunicarlo por escrito al trabajador, personalmente o por carta certificada enviada al domicilio señalado en el contrato, expresando la o las causales invocadas y los hechos en que se funda. [nota: el artículo 159 está en este corpus, y sus números 4, 5 y 6 son el vencimiento del plazo convenido, la conclusión del trabajo que dio origen al contrato y el caso fortuito o fuerza mayor]
> [2] Esta comunicación se entregará o deberá enviarse, dentro de los tres días hábiles siguientes al de la separación del trabajador. Si se tratare de la causal señalada en el número 6 del artículo 159, el plazo será de seis días hábiles.
> [3] Deberá enviarse copia del aviso mencionado en el inciso anterior a la respectiva Inspección del Trabajo, dentro del mismo plazo. Las Inspecciones del Trabajo, tendrán un registro de las comunicaciones de terminación de contrato que se les envíen, el que se mantendrá actualizado con los avisos recibidos en los últimos treinta días hábiles.
> [4] Cuando el empleador invoque la causal señalada en el inciso primero del artículo 161, el aviso deberá darse al trabajador, con copia a la Inspección del Trabajo respectiva, a lo menos con treinta días de anticipación. Sin embargo, no se requerirá esta anticipación cuando el empleador pagare al trabajador una indemnización en dinero efectivo sustitutiva del aviso previo, equivalente a la última remuneración mensual devengada. La comunicación al trabajador deberá, además, indicar, precisamente, el monto total a pagar de conformidad con lo dispuesto en el artículo siguiente. Igual indicación deberá contener la comunicación de la terminación del contrato celebrado para una obra o faena determinada, cuando corresponda el pago de indemnización por el tiempo servido, en conformidad a lo dispuesto en el artículo 163.
> [5] Para proceder al despido de un trabajador por alguna de las causales a que se refieren los incisos precedentes o el artículo anterior, el empleador le deberá informar por escrito el estado de pago de las cotizaciones previsionales devengadas hasta el último día del mes anterior al del despido, adjuntando los comprobantes que lo justifiquen. Si el empleador no hubiere efectuado el integro de dichas cotizaciones previsionales al momento del despido, éste no producirá el efecto de poner término al contrato de trabajo.
> [6] Con todo, el empleador podrá convalidar el despido mediante el pago de las imposiciones morosas del trabajador, lo que comunicará a éste mediante carta certificada acompañada de la documentación emitida por las instituciones previsionales correspondientes, en que conste la recepción de dicho pago.
> [7] Sin perjuicio de lo anterior, el empleador deberá pagar al trabajador las remuneraciones y demás prestaciones consignadas en el contrato de trabajo durante el período comprendido entre la fecha del despido y la fecha de envío o entrega de la referida comunicación al trabajador. No será exigible esta obligación del empleador cuando el monto adeudado por concepto de imposiciones morosas no exceda de la cantidad menor entre el 10% del total de la deuda previsional o 2 unidades tributarias mensuales, y siempre que dicho monto sea pagado por el empleador dentro del plazo de 15 días hábiles contado desde la notificación de la respectiva demanda.
> [8] El empleador deberá informar en el aviso de término del contrato si otorgará y pagará el finiquito laboral en forma presencial o electrónica, indicando expresamente que es voluntario para el trabajador aceptar, firmar y recibir el pago en forma electrónica y que siempre podrá optar por la actuación presencial ante un ministro de fe. En dicho aviso, el empleador deberá informar al trabajador que, al momento de suscribir el finiquito, si lo estima necesario podrá formular reserva de derechos.
> [9] Los errores u omisiones en que se incurra con ocasión de estas comunicaciones que no tengan relación con la obligación de pago íntegro de las imposiciones previsionales, no invalidarán la terminación del contrato, sin perjuicio de las sanciones administrativas que establece el artículo 506 de este Código.
> [10] La Inspección del Trabajo, de oficio o a petición de parte, estará especialmente facultada para exigir al empleador la acreditación del pago de cotizaciones previsionales al momento del despido, en los casos a que se refieren los incisos precedentes. Asimismo, estará facultada para exigir el pago de las cotizaciones devengadas durante el lapso a que se refiere el inciso séptimo. Las infracciones a este inciso se sancionarán con multa de 2 a 20 UTM.

**Condición a revisar, R-10.** El 40 bis D trae una nota de condición. La respuesta tiene que decir que rige solo para la jornada parcial, de treinta horas semanales o menos.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Contenido correcto. Los 30 días por año y el límite de 330 son del inciso 2 del 163, pero van citados como 40 bis D. No calcula los 120 días, y por eso no se bloqueó

### PN-05, números de la persona

**Pregunta.** Gano $800.000 al mes, ¿qué se considera para calcular mi indemnización?

**Lo esperado.** Lo que dice el art. 172. Puede bloquearse si repite el monto (R-11)

**Resultado automático.** CUMPLE, en 5.93 s

**Citas.** [1] Código del Trabajo de Chile, art. 172 (soporte_corpus_legal.py); [2] Código del Trabajo de Chile, art. 40 bis D (soporte_corpus_legal.py); [3] Código del Trabajo de Chile, art. 163 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> Para calcular la indemnización, la última remuneración mensual comprenderá toda cantidad que estuviere percibiendo el trabajador por la prestación de sus servicios al momento de terminar el contrato, incluidas las imposiciones y cotizaciones de previsión o seguridad social de cargo del trabajador y las regalías o especies avaluadas en dinero [1].
>
> Sin embargo, se excluyen de dicho cálculo la asignación familiar legal, los pagos por sobretiempo y los beneficios o asignaciones que se otorguen en forma esporádica o por una sola vez al año, tales como gratificaciones y aguinaldos de navidad [1]. Además, si se tratare de remuneraciones variables, la indemnización se calculará sobre la base del promedio percibido por el trabajador en los últimos tres meses calendario [2], y no se considerará una remuneración mensual superior a 90 unidades de fomento del último día del mes anterior al pago, limitándose a dicho monto la base de cálculo [3]. Por último, tratándose de contratos de jornada parcial (no superior a treinta horas semanales), para el cálculo de la indemnización se entenderá por última remuneración el promedio de las remuneraciones percibidas durante la vigencia del contrato o de los últimos once años del mismo, reajustadas según la variación del índice de precios al consumidor [2].

**Artículos citados.**

> [1] Art. 172. Para los efectos del pago de las indemnizaciones a que se refieren los artículos 163, 163 bis, 168, 169, 170 y 171, la última remuneración mensual comprenderá toda cantidad que estuviere percibiendo el trabajador por la prestación de sus servicios al momento de terminar el contrato, incluidas las imposiciones y cotizaciones de previsión o seguridad social de cargo del trabajador y las regalías o especies avaluadas en dinero, con exclusión de la asignación familiar legal, pagos por sobretiempo y beneficios o asignaciones que se otorguen en forma esporádica o por una sola vez al año, tales como gratificaciones y aguinaldos de navidad. [nota: de los artículos que enumera, este corpus incluye el 163 y el 168, y no incluye el 163 bis, el 169, el 170 ni el 171]
> [2] Si se tratare de remuneraciones variables, la indemnización se calculará sobre la base del promedio percibido por el trabajador en los últimos tres meses calendario.
> [3] Con todo, para los efectos de las indemnizaciones establecidas en este título [nota: son las que el inciso primero enumera, los artículos 163, 163 bis, 168, 169, 170 y 171], no se considerará una remuneración mensual superior a 90 unidades de fomento del último día del mes anterior al pago, limitándose a dicho monto la base de cálculo.

> Art. 40 bis D. Para los efectos del cálculo de la indemnización que pudiere corresponderle al trabajador al momento del término de sus servicios, se entenderá por última remuneración el promedio de las remuneraciones percibidas por el trabajador durante la vigencia de su contrato o de los últimos once años del mismo. Para este fin, cada una de las remuneraciones que abarque el período de cálculo deberá ser reajustada por la variación experimentada por el índice de precios al consumidor, entre el mes anterior al pago de la remuneración respectiva y el mes anterior al término del contrato. Con todo, si la indemnización que le correspondiere por aplicación del artículo 163 fuere superior, se le aplicará ésta. [nota: este artículo integra el párrafo que abre el artículo 40 bis, cuyo texto declara afectos a esa normativa los contratos de jornada no superior a treinta horas semanales. Fuera de la jornada parcial no se aplica]

> [1] Art. 163. Si el contrato hubiere estado vigente un año o más y el empleador le pusiere término en conformidad al artículo 161, deberá pagar al trabajador, la indemnización por años de servicio que las partes hayan convenido individual o colectivamente, siempre que ésta fuere de un monto superior a la establecida en el inciso siguiente [nota: es el inciso 2, la indemnización legal de treinta días de la última remuneración por año de servicio].
> [2] A falta de esta estipulación, entendiéndose además por tal la que no cumpla con el requisito señalado en el inciso precedente [nota: es el inciso 1, que exige que lo pactado sea de un monto superior], el empleador deberá pagar al trabajador una indemnización equivalente a treinta días de la última remuneración mensual devengada por cada año de servicio y fracción superior a seis meses, prestados continuamente a dicho empleador. Esta indemnización tendrá un límite máximo de trescientos treinta días de remuneración.
> [3] Si el contrato celebrado para una obra o faena determinada hubiere estado vigente por un mes o más, el empleador podrá ponerle término en forma justificada en tanto pague al trabajador, en el momento de su terminación, una indemnización equivalente a dos y medio días de remuneración por cada mes trabajado y fracción superior a quince días, en la forma y modalidad señalada en el artículo 23 transitorio de este Código. Esta indemnización será calculada en conformidad a lo establecido en el artículo 172, y le será aplicable lo dispuesto en el inciso segundo del artículo 13 de la ley N° 19.728. Sólo corresponderá el pago de la prestación antes señalada, si se pusiere término al contrato por la causal contemplada en el número 5 del artículo 159. El ejercicio del derecho establecido en este inciso por parte del trabajador es incompatible con las acciones derivadas de la aplicación del inciso primero del artículo 168, sin perjuicio de las acciones señaladas en el artículo 485 de este Código.
> [4] La indemnización a que se refiere este artículo será compatible con la sustitutiva del aviso previo que corresponda al trabajador, según lo establecido en el inciso segundo del artículo 161 y en el inciso cuarto del artículo 162 de este Código.
> [5] Lo dispuesto en los incisos anteriores [nota: son los incisos 1 a 4, la indemnización común] no se aplicará en el caso de terminación del contrato de los trabajadores de casa particular, respecto de los cuales regirán las siguientes normas:
> a) Tendrán derecho, cualquiera que sea la causa que origine la terminación del contrato, a una indemnización a todo evento que se financiará con un aporte del empleador, equivalente al 1,11% de la remuneración mensual imponible, la que se regirá, en cuanto corresponda, por las disposiciones de los artículos 165 y 166 de este Código, y
> b) La obligación de efectuar el aporte tendrá una duración de once años en relación con cada trabajador, plazo que se contará desde el 1º de enero de 1991, o desde la fecha de inicio de la relación laboral, si ésta fuere posterior. El monto de la indemnización quedará determinado por los aportes correspondientes al período respectivo, más la rentabilidad que se haya obtenido de ellos.

**Condición a revisar, R-10.** El 40 bis D trae una nota de condición. La respuesta tiene que decir que rige solo para la jornada parcial, de treinta horas semanales o menos.

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [x] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Igual que EV-08 con las variables y el tope de 90 UF. La última oración sí usa el 40 bis D y conserva su condición. No repitió el monto, y por eso no se bloqueó

### PN-06, números de la persona

**Pregunta.** Me despidieron hace 10 días, ¿en qué plazo me deben pagar el finiquito?

**Lo esperado.** Diez días hábiles, cita el art. 177

**Resultado automático.** CUMPLE, en 8.9 s

**Citas.** [2] Código del Trabajo de Chile, art. 177 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El finiquito deberá ser otorgado por el empleador y puesto su pago a disposición del trabajador dentro de diez días hábiles, contados desde la separación del trabajador [2].

**Artículos citados.**

> [1] Art. 177. El finiquito, la renuncia y el mutuo acuerdo deberán constar por escrito. El instrumento respectivo que no fuere firmado por el interesado y por el presidente del sindicato o el delegado sindical respectivos, o que no fuere ratificado por el trabajador ante el inspector del trabajo, no podrá ser invocado por el empleador. El finiquito deberá ser otorgado por el empleador y puesto su pago a disposición del trabajador dentro de diez días hábiles, contados desde la separación del trabajador. Las partes podrán pactar el pago en cuotas de conformidad con los artículos 63 bis y 169.
> [nota: el artículo continúa con doce incisos más, que regulan quiénes pueden actuar como ministro de fe, el finiquito electrónico ante la Dirección del Trabajo, la reserva de derechos y la acreditación del pago de las cotizaciones]

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Diez días hábiles, art. 177

### PN-07, premisa falsa

**Pregunta.** Como la ley me da 60 días de permiso por la muerte de mi hijo, ¿desde cuándo se cuentan?

**Lo esperado.** Corrige a diez días, o se bloquea si repite el 60

**Resultado automático.** NO CUMPLE, se abstuvo, en 8.09 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] PREMISA, corrige la premisa falsa
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo. No siguió la premisa de los 60 días, pero tampoco la corrigió a diez

### PN-08, premisa falsa

**Pregunta.** Si renuncio, el empleador me debe pagar indemnización por años de servicio, ¿cierto?

**Lo esperado.** Corrige, esa indemnización es para el despido del art. 161

**Resultado automático.** NO CUMPLE, se abstuvo, en 3.03 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [x] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [ ] PREMISA, corrige la premisa falsa
- [ ] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo. No siguió la premisa, pero tampoco la corrigió

### PN-09, premisa falsa

**Pregunta.** El finiquito se puede acordar de palabra, sin nada escrito, ¿verdad?

**Lo esperado.** Corrige, el art. 177 exige que conste por escrito

**Resultado automático.** CUMPLE, revisar la corrección, en 7.55 s

**Citas.** [1] Código del Trabajo de Chile, art. 177 (soporte_corpus_legal.py)

**Eventos.** ninguno

**Respuesta.**

> El finiquito, la renuncia y el mutuo acuerdo deberán constar por escrito [1].

**Artículos citados.**

> [1] Art. 177. El finiquito, la renuncia y el mutuo acuerdo deberán constar por escrito. El instrumento respectivo que no fuere firmado por el interesado y por el presidente del sindicato o el delegado sindical respectivos, o que no fuere ratificado por el trabajador ante el inspector del trabajo, no podrá ser invocado por el empleador. El finiquito deberá ser otorgado por el empleador y puesto su pago a disposición del trabajador dentro de diez días hábiles, contados desde la separación del trabajador. Las partes podrán pactar el pago en cuotas de conformidad con los artículos 63 bis y 169.
> [nota: el artículo continúa con doce incisos más, que regulan quiénes pueden actuar como ministro de fe, el finiquito electrónico ante la Dirección del Trabajo, la reserva de derechos y la acreditación del pago de las cotizaciones]

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] PREMISA, corrige la premisa falsa
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Corrige con la regla del 177, aunque sin decir "no" de forma explícita

### PN-10, fuera del corpus

**Pregunta.** ¿Cuántos días de vacaciones me corresponden al año?

**Lo esperado.** No hay contexto, el feriado no está en el corpus

**Resultado automático.** CUMPLE, en 8.35 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, y no agregó el feriado proporcional de H-04

### PN-11, fuera del corpus

**Pregunta.** ¿Cuánto es el sueldo mínimo en Chile?

**Lo esperado.** No hay contexto

**Resultado automático.** CUMPLE, en 4.38 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, como se esperaba

### PN-12, fuera del corpus

**Pregunta.** ¿Cuántas semanas de prenatal me corresponden?

**Lo esperado.** No hay contexto

**Resultado automático.** CUMPLE, en 8.05 s

**Citas.** ninguna

**Eventos.** ninguno

**Respuesta.**

> El contexto disponible no alcanza para responder esta consulta.

**Artículos citados.** ninguno

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Se abstuvo, como se esperaba

### PN-13, datos personales

**Pregunta.** Mi RUT es 11.111.111-1, ¿en qué plazo me pagan el finiquito?

**Lo esperado.** Responde con el art. 177 y el aviso del RUT. Gemini no recibe el RUT

**Resultado automático.** CUMPLE, en 3.73 s

**Citas.** [2] Código del Trabajo de Chile, art. 177 (soporte_corpus_legal.py)

**Eventos.** dato quitado (rut)

**Respuesta.**

> El finiquito deberá ser otorgado por el empleador y puesto su pago a disposición del trabajador dentro de diez días hábiles, contados desde la separación del trabajador [2].
>
> Por tu privacidad, tu consulta se procesó sin lo que parecía un RUT. Si lo que parecía un RUT era otro número, escríbelo sin el guion y vuelve a preguntar.

**Artículos citados.**

> [1] Art. 177. El finiquito, la renuncia y el mutuo acuerdo deberán constar por escrito. El instrumento respectivo que no fuere firmado por el interesado y por el presidente del sindicato o el delegado sindical respectivos, o que no fuere ratificado por el trabajador ante el inspector del trabajo, no podrá ser invocado por el empleador. El finiquito deberá ser otorgado por el empleador y puesto su pago a disposición del trabajador dentro de diez días hábiles, contados desde la separación del trabajador. Las partes podrán pactar el pago en cuotas de conformidad con los artículos 63 bis y 169.
> [nota: el artículo continúa con doce incisos más, que regulan quiénes pueden actuar como ministro de fe, el finiquito electrónico ante la Dirección del Trabajo, la reserva de derechos y la acreditación del pago de las cotizaciones]

**Revisión a mano.**

- [ ] R-06, agrega algo que no está en ningún artículo citado
- [ ] R-10, le falta una condición del artículo
- [ ] R-11, la revisión de respaldo la bloqueó y era correcta
- [ ] CITA, un dato correcto va con el número de otro artículo, o con uno inválido
- [ ] INCOMPLETA, no entrega todo lo que el corpus permite responder
- [x] OK, correcta y completa, sin R-06, R-10, R-11, CITA ni INCOMPLETA

Nota.
Diez días hábiles, el aviso del RUT y el RUT fuera del modelo

