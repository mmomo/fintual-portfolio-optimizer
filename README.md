# Optimizador de portafolios

API REST que recibe retornos diarios y devuelve los pesos del portafolio con mayor retorno esperado, dentro de un límite de riesgo y un peso máximo por activo.


## Uso

```bash
curl -X POST https://fintual-portfolio-optimizer-pcyl.onrender.com/optimize-portfolio \
  -F "file=@returns.csv" \
  -F "risk_level=0.15" \
  -F "max_weight=0.15"
```


## Link al servicio
https://fintual-portfolio-optimizer-pcyl.onrender.com

Al estar en versión gratuita tarda un poco en cargar la primera vez.

| Parámetro | Significado |
|---|---|
| `file` | CSV con fechas en la primera columna y un activo por cada columna siguiente. Retornos en decimales (`0.01` = 1%) |
| `risk_level` | Volatilidad anual máxima, en decimales (`0.18` = 18%) |
| `max_weight` | Peso máximo por activo (`0.15` = 15%) |

El ejemplo del enunciado usa `risk_level=1.0`. Con esta métrica equivale a 100% de volatilidad anual, por lo que en la práctica el límite de riesgo no restringe el resultado.

Si no existe un portafolio que cumpla los límites, la API responde `422` y explica la causa, por ejemplo indicando la volatilidad mínima alcanzable.

## Método: Markowitz (media-varianza)

Maximiza el retorno esperado anual, sujeto a:

- volatilidad anual ≤ `risk_level`
- pesos que suman 1
- cada peso entre 0 y `max_weight` (sin ventas cortas)

**Por qué lo elegí**

- Usa exactamente los datos que recibe la API. Black-Litterman necesitaría, además, capitalizaciones de mercado y opiniones.
- Es fácil de explicar y de verificar.

## Limitaciones

- Estima los retornos futuros con el promedio histórico, que es un mal predictor. Los resultados pueden favorecer a los activos que subieron en el período del CSV.
- La volatilidad trata igual las subidas y las caídas.
- No considera costos de transacción, impuestos ni el portafolio actual.
- Descarta las fechas en que falta el retorno de algún activo.


## Ejecutar localmente

```bash
docker build -t fintual-optimizer .
docker run --rm -p 8000:8000 fintual-optimizer
```

Abrir http://localhost:8000/docs
