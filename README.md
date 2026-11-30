# Real Estate – Módulo para Odoo 19

Módulo de anuncios inmobiliarios desarrollado siguiendo el tutorial oficial
[Server Framework 101](https://www.odoo.com/documentation/19.0/developer/tutorials/server_framework_101.html)
de Odoo 19, con mejoras adicionales.

## Módulos

| Módulo | Qué hace |
| --- | --- |
| `estate` | Propiedades, tipos, etiquetas y ofertas de compra, con todo su flujo de venta |
| `estate_account` | Módulo puente: al vender una propiedad crea la factura de comisión (6% + 100 de gastos administrativos) |
| `estate_visit` | Agenda de visitas a propiedades con vista de calendario, estados y chatter |
| `estate_crm` | Módulo puente con CRM: cada oferta crea una oportunidad; aceptarla la marca ganada y rechazarla, perdida |

## Funcionalidades

- Propiedades con flujo de estados: Nueva → Oferta recibida → Oferta aceptada → Vendida / Cancelada
- Ofertas con fecha límite calculada, aceptación y rechazo
- Campos calculados (área total, mejor oferta) y onchange (jardín)
- Restricciones SQL y Python (precios positivos, nombres únicos, venta mínima al 90% del precio esperado)
- Vistas de lista, formulario, búsqueda y kanban, con colores y botones condicionales
- Herencia de `res.users`: cada vendedor ve sus propiedades disponibles en su ficha
- Factura automática al vender (`estate_account`)

## Mejoras adicionales al tutorial

- **Pruebas unitarias:** 21 pruebas automáticas en los 4 módulos
- **Historial y chatter:** seguimiento de cambios, mensajes y actividades (`mail.thread`)
- **Traducción al español:** `i18n/es_419.po` en los 4 módulos
- **Datos de demostración:** 30 propiedades, 47 ofertas y 16 visitas en la CDMX
- Reglas de negocio extra: no se vende sin oferta aceptada ni se oferta por una propiedad vendida

## Instalación

Requisitos: Odoo 19 Community, Python 3.12, PostgreSQL 13 o superior.

```bash
git clone https://github.com/fjmp-dev/Real-Estate_modulo.git
python odoo-bin --addons-path=addons,/ruta/a/Real-Estate_modulo -d mi_base -i estate,estate_account,estate_visit,estate_crm --with-demo
```

## Pruebas

```bash
python odoo-bin --addons-path=addons,/ruta/a/Real-Estate_modulo -d mi_base -u estate,estate_account,estate_visit,estate_crm \
    --test-enable --test-tags /estate,/estate_account,/estate_visit,/estate_crm --stop-after-init
```

Resultado esperado: `0 failed, 0 error(s) of 21 tests`.

## Autor

Francisco Javier Martínez Peña
