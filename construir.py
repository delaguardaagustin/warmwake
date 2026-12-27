# -*- coding: utf-8 -*-
"""
Generador de warmwake.com (estudio internacional de SENTRY-CODE).

Escribe, desde UNA plantilla y UN diccionario de textos {en, es}:
  index.html      -> inglés, en la raíz (https://warmwake.com/)
  es/index.html   -> español (https://warmwake.com/es/)
  404.html, robots.txt, sitemap.xml, CNAME

Uso:
  py -3.11 construir.py              # solo los HTML y archivos de texto
  py -3.11 construir.py --imagenes   # además favicons y og-image (necesita Chrome y Pillow)

Para cambiar un texto: búsquelo en TEXTOS, OBRAS, SERVICIOS, PASOS o PREGUNTAS
(cada uno tiene su versión 'en' y 'es') y vuelva a correr el script.
No edite index.html ni es/index.html a mano: se sobrescriben.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
DOMINIO = 'https://warmwake.com'
WA_NUMERO = '56974479565'
CORREO = 'contacto@sentry-code.cl'
TELEFONO = '+56 9 7447 9565'

# ============================================================================
# PRECIOS
# PRECIO USD: US$290 la página y US$29 al mes la mantención (Agustín, 27-12-2026).
# Mientras 'en' sea None, la versión en inglés NO muestra monto: dice
# «One-time payment · quote in your currency» y ofrece cotizar por WhatsApp.
# Cuando lo defina, ponga el texto aquí (por ejemplo 'US$ 000') y vuelva a
# correr construir.py: se actualiza la portada, la tabla de precios, los
# servicios y la barra del celular de una vez.
# ============================================================================
PRECIO_WEB = {'en': 'US$290', 'es': '$80.000'}   # USD decidido por Agustín el 27-12-2026
MANTENCION = {'en': 'US$29', 'es': '$15.000'}   # USD decidido por Agustín el 27-12-2026
MONEDA = {'en': '', 'es': 'CLP'}

IDIOMAS = ('en', 'es')


def wa(texto):
    """Enlace de WhatsApp con el mensaje ya escrito."""
    return f'https://wa.me/{WA_NUMERO}?text=' + quote(texto, safe='')


# ============================================================================
# TEXTOS SUELTOS  (clave -> (inglés, español))
# Pueden llevar HTML. Los [[...]] de la plantilla se reemplazan con estos.
# ============================================================================
TEXTOS = {
    'html_lang': ('en', 'es'),
    'og_locale': ('en_US', 'es_CL'),
    'title': ('Warmwake · Websites for businesses, built before you pay',
              'Warmwake · Páginas web para negocios, hechas antes de que pague'),
    'description': ("I build your business website before you pay: you see it live and, if you don't like it, you don't pay. Warmwake is the international studio of SENTRY-CODE.",
                    'Le armo la página web de su negocio antes de que pague: la ve publicada y, si no le gusta, no la paga. $80.000 CLP, pago único. Warmwake es el estudio internacional de SENTRY-CODE.'),
    'saltar': ('Skip to content', 'Saltar al contenido'),
    'nav_aria': ('Sections', 'Secciones'),
    'nav_work': ('Work', 'Trabajos'),
    'nav_how': ('How I work', 'Cómo trabajo'),
    'nav_pricing': ('Pricing', 'Precios'),
    'nav_services': ('Services', 'Servicios'),
    'nav_faq': ('FAQ', 'Preguntas'),
    'idioma_aria': ('Language', 'Idioma'),
    'marca_aria': ('Warmwake, back to top', 'Warmwake, volver al inicio'),

    # portada
    'saludo': ('Hi, I’m <strong>Agustín de la Guarda</strong>, from Warmwake.',
               'Hola, soy <strong>Agustín de la Guarda</strong>, de Warmwake.'),
    'h1': ('Your business website, <em>built before you pay.</em>',
           'La página web de su negocio, <em>hecha antes de que pague.</em>'),
    'oferta': ("I build it with your photos, your services and your reviews, and send it to you live. Browse it on your phone and, if you don't like it, you pay nothing.",
               'La armo con sus fotos, sus servicios y sus reseñas, y se la mando publicada. La recorre en su celular y, si no le gusta, no paga nada.'),
    'ficha_1': ('Your own domain and hosting for the first year', 'Dominio propio y hosting el primer año'),
    'ficha_2': ('3 months of changes at no cost', '3 meses de cambios sin costo'),
    'btn_demo': ('Ask for my demo on WhatsApp', 'Pedir mi demo por WhatsApp'),
    'btn_ver': ('See the work', 'Ver trabajos'),
    'tambien': ('I also build <a href="#services">custom systems and automations</a>.',
                'También hago <a href="#services">sistemas a medida, automatizaciones y soporte de PC</a>.'),
    'relacion': ('Warmwake is the international studio of SENTRY-CODE. Based in Chile, working with businesses worldwide.',
                 'Warmwake es el estudio internacional de SENTRY-CODE. Atiendo desde Chile.'),
    'vitrina_aria': ('See carlaashly.cl live, a website built for a client (opens in a new tab)',
                     'Ver en vivo carlaashly.cl, una página hecha para un cliente (se abre en otra pestaña)'),

    # franja de clientes
    'prueba_aria': ('Clients with their website live', 'Clientes con su página publicada'),
    'prueba_titulo': ('13 websites live and in use', '13 páginas publicadas y en uso'),
    'prueba_nota': ('SENTRY-CODE clients in Chile', 'Clientes de SENTRY-CODE en Chile'),

    # trabajos
    'work_h2': ('Real work, live and in use.', 'Trabajos reales, publicados y en uso.'),
    'work_p': ("Thirteen websites for real SENTRY-CODE clients in Chile, live and used by their customers. Open any of them: they're live (and in Spanish).",
               'Trece sitios de clientes reales de SENTRY-CODE en Chile, publicados y con sus clientes usándolos. Abra cualquiera: están en vivo.'),
    'nueva_pestana': (' (opens in a new tab)', ' (se abre en otra pestaña)'),
    'mas_obras': ('Video walkthroughs (in Spanish, on sentry-code.cl)', 'Ver los recorridos en video'),

    # quién soy
    'about_h2': ('Behind Warmwake there’s <span class="junto">just one person.</span>',
                 'Detrás de Warmwake hay <span class="junto">una sola persona.</span>'),
    'about_1': ("My name is Agustín de la Guarda. I'm 24 and from Valdivia, Chile. I'm a computer technician, and I'm in my third year of Cybersecurity Engineering at Universidad Mayor.",
                'Me llamo Agustín de la Guarda, tengo 24 años y soy de Valdivia. Soy técnico en computación e informática y estudio Ingeniería en Ciberseguridad en la Universidad Mayor, donde voy en tercer año.'),
    'about_2': ('I work alone: the person who answers your WhatsApp is the same one who builds your website.',
                'Trabajo solo: quien le contesta el WhatsApp es el mismo que arma su página.'),
    'about_3': ('Warmwake is the international studio of SENTRY-CODE, the studio where I build websites for businesses in Chile.',
                'Warmwake es el estudio internacional de SENTRY-CODE, con el que hago páginas web para negocios en Chile.'),

    # cómo trabajo
    'how_h2': ('How I work, in four steps', 'Cómo trabajo, en cuatro pasos'),
    'how_p': ("This is how I build every website, from the first message until it's in your name.",
              'Así hago cada página web, desde el primer mensaje hasta que queda a su nombre.'),
    'garantia': ("If you don't like it, <em>you don't pay.</em>", 'Si no le gusta, <em>no paga nada.</em>'),
    'btn_garantia': ('I want to see my demo', 'Quiero ver mi demo'),

    # precios
    'pricing_h2': ('Clear pricing', 'Precios claros'),
    'pricing_p': ('Three ways to get your business online, with no fine print and no paying before you see the site.',
                  'Tres formas de tener su negocio en internet, sin letra chica y sin pagar antes de ver la página.'),
    'plan_web': ('Website', 'Página web'),
    'plan_web_para': ('So people find you and message you.', 'Para que lo encuentren y le escriban.'),
    'plan_web_1': ('Design with your brand, photos and services', 'Diseño con su marca, fotos y servicios'),
    'plan_web_2': ('Orders or bookings that arrive on WhatsApp', 'Pedidos o reservas que llegan por WhatsApp'),
    'plan_web_3': ('Your own domain for one year, hosting included', 'Dominio propio por un año y hosting incluidos'),
    'plan_web_4': ('3 months of changes at no cost', '3 meses de cambios sin costo'),
    'plan_pres': ('Full presence<span class="nuevo">Recommended</span>', 'Presencia completa<span class="nuevo">Recomendado</span>'),
    'plan_pres_para': ('So people find you, message you and buy from you.', 'Para que lo encuentren, le escriban y le compren.'),
    'plan_pres_monto': ('Quoted <span>for your business</span>', 'Se cotiza <span>según su negocio</span>'),
    'plan_pres_1': ('Everything in the website plan', 'Todo lo de la página web'),
    'plan_pres_2': ('Google Business Profile ready: hours, photos and review button', 'Ficha de Google lista: horario, fotos y botón de reseñas'),
    'plan_pres_3': ('Help with Instagram and Facebook ads', 'Apoyo con anuncios en Instagram y Facebook'),
    'plan_pres_4': ('You set the ad budget, separately', 'El presupuesto de los anuncios lo define usted, aparte'),
    'plan_pres_btn': ('Get a quote for the package', 'Cotizar paquete'),
    'plan_mes': ('Monthly plan', 'Plan mensual'),
    'plan_mes_para': ("So your website doesn't stand still.", 'Para que su página no quede quieta.'),
    'plan_mes_1': ('Price, text and photo changes', 'Cambios de precios, textos y fotos'),
    'plan_mes_2': ('Your Google Business Profile kept up to date', 'Su ficha de Google al día'),
    'plan_mes_3': ('I check every month that everything works', 'Reviso cada mes que todo funcione'),
    'plan_mes_4': ('Optional: only if you need it', 'Opcional: lo toma solo si lo necesita'),
    'plan_mes_btn': ('Ask about it', 'Consultar'),
    'letra': ('Need something bigger? Automations and custom systems are quoted separately. <a href="#services">See services</a>',
              '¿Necesita algo más grande? Automatizaciones y sistemas a medida se cotizan aparte. <a href="#services">Ver servicios</a>'),

    # servicios
    'services_h2': ('What I do', 'Lo que hago'),
    'services_p': ('From your first website to the system that keeps your day-to-day in order.',
                   'Desde la primera página web hasta el sistema que ordena el día a día, y el soporte del computador con que trabaja.'),

    # preguntas
    'faq_h2': ('Frequently asked questions', 'Preguntas frecuentes'),

    # cierre
    'cierre_h2': ('Shall I build yours?', '¿Le armo la suya?'),
    'cierre_p': ("Tell me what you need and I'll get back to you today. Based in Chile, working with businesses worldwide.",
                 'Cuénteme qué necesita, sea una página web o ayuda con su computador, y le respondo hoy mismo.'),
    'btn_cierre': ('Message me on WhatsApp', 'Escribirme por WhatsApp'),

    # pie
    'pie': ('Warmwake · The international studio of <span class="junto">SENTRY-CODE</span> · Based in Chile, working with businesses worldwide',
            'Warmwake · Estudio internacional de <span class="junto">SENTRY-CODE</span> · Páginas web, sistemas y automatizaciones · Chile'),
    'pie_aria': ('Other links', 'Otros enlaces'),
    'pie_sentry': ('SENTRY-CODE (Chile)', 'SENTRY-CODE (Chile)'),
}

# Mensajes de WhatsApp ya escritos
MENSAJES = {
    'hola': ("Hi, I saw your website and I'd like a quote", 'Hola, vi su página y quiero cotizar'),
    'demo': ("Hi, I'd like to see a demo of my business website", 'Hola, quiero ver una demo de la página de mi negocio'),
    'plan_web': ("Hi, I'm interested in the US$290 website", 'Hola, me interesa la página web de $80.000'),
    'presencia': ("Hi, I'm interested in the Full presence package (website + Google + ads)",
                  'Hola, me interesa el paquete Presencia completa (web + Google + anuncios)'),
    'mensual': ("Hi, I'd like to know more about the US$29 monthly plan", 'Hola, quiero saber más del plan mensual de $15.000'),
}

# ============================================================================
# CÓMO TRABAJO
# ============================================================================
PASOS = [
    {'en': ('I build your website', 'Tell me about your business on WhatsApp, or send me your Instagram or your Google Business Profile. I build it with your photos, your services, your reviews and the way you work.'),
     'es': ('Le armo la página', 'Me cuenta su rubro por WhatsApp, o me pasa su Instagram o su ficha de Google. La armo con sus fotos, sus servicios, sus reseñas y su forma de atender.')},
    {'en': ('You see it working', 'I send you the link so you can browse it on your phone and your computer, and ask for any changes you want.'),
     'es': ('La ve funcionando', 'Le mando el enlace para que la recorra en el celular y en el computador, y pida los cambios que quiera.')},
    {'en': ('If you like it, you pay', "Only then do you pay, once. If you don't like it, you pay nothing and I take it down."),
     'es': ('Si le gusta, la paga', 'Recién ahí paga, una sola vez. Si no le gusta, no paga nada y la doy de baja.')},
    {'en': ('Live on your own domain in 48 hours', 'It goes live on your own domain, with hosting and 3 months of changes included.'),
     'es': ('Publicada con su dominio en 48 horas', 'Queda con su propio dominio, con hosting y 3 meses de cambios incluidos.')},
]

# ============================================================================
# TRABAJOS: clientes reales de SENTRY-CODE (datos copiados de sentry-code.cl)
# ============================================================================
OBRAS = [
    {'nombre': 'Viva Sushi', 'url': 'https://www.vivasushi.cl/', 'host': 'vivasushi.cl', 'img': 'viva-sushi', 'destacada': True,
     'rubro': ('Sushi bar · San Ramón', 'Sushería · San Ramón'),
     'que': ('Ordering site with the full menu and a search bar. Customers build their order for dine-in, takeout or delivery, and it reaches the restaurant on WhatsApp already written out.',
             'Página de pedidos con la carta completa y buscador. El cliente arma su pedido para servir, llevar o delivery y le llega por WhatsApp ya escrito.'),
     'datos': (['153 products', '6 payment methods', 'Own domain'], ['153 productos', '6 medios de pago', 'Dominio propio'])},
    {'nombre': 'Transportes Obelisco', 'url': 'https://www.transportesobelisco.cl/', 'host': 'transportesobelisco.cl', 'img': 'transportes-obelisco',
     'rubro': ('Moving and freight · Santiago', 'Fletes y mudanzas · Santiago'),
     'que': ('A real video on the hero, a gallery of jobs and a quote builder that leaves the WhatsApp message ready to send.',
             'Video real en la portada, galería de trabajos y un cotizador que deja el mensaje de WhatsApp listo para enviar.'),
     'datos': (['Quote builder', 'Meta ad', 'Google Business Profile'], ['Cotizador', 'Anuncio en Meta', 'Ficha de Google'])},
    {'nombre': 'Carla Ashly', 'url': 'https://carlaashly.cl/', 'host': 'carlaashly.cl', 'img': 'carla-ashly',
     'rubro': ('Beauty salon · San Miguel', 'Salón de belleza · San Miguel'),
     'que': ('Color, cuts, nails and facials, videos from the salon and appointments booked on WhatsApp.',
             'Servicios de color, cortes, uñas y limpieza facial, videos del salón y hora agendada por WhatsApp.'),
     'datos': (['334 reviews on display', 'Videos', 'WhatsApp booking'], ['334 reseñas a la vista', 'Videos', 'Hora por WhatsApp'])},
    {'nombre': 'Construcciones JM', 'url': 'https://construccionesjm.cl/', 'host': 'construccionesjm.cl', 'img': 'construcciones-jm',
     'rubro': ('Construction and finishing · Santiago', 'Construcción y terminaciones · Santiago'),
     'que': ('Their real projects in photos and videos, how they work step by step and quotes straight on WhatsApp.',
             'Sus obras reales en fotos y videos, cómo trabajan paso a paso y cotización directa por WhatsApp.'),
     'datos': (['5.0 on Google', '60+ project photos', 'Videos'], ['5,0 en Google', '+60 fotos de obras', 'Videos'])},
    {'nombre': 'Residencia Senior Wall', 'url': 'https://residenciaseniorwall.cl/', 'host': 'residenciaseniorwall.cl', 'img': 'residencia',
     'rubro': ('Long-stay senior residence · San Carlos', 'Residencia de larga estadía · San Carlos'),
     'que': ("Services, visit requests with email confirmation, a Q&amp;A assistant and a privacy policy under Chile's Law 21.719.",
             'Servicios, solicitud de visita con confirmación por correo, asistente de preguntas y política de privacidad según la Ley 21.719.'),
     'datos': (['Visit scheduling', 'Assistant', 'Internal system'], ['Agenda de visitas', 'Asistente', 'Sistema interno'])},
    {'nombre': 'Festival Pewma Antü', 'url': 'https://festivalpewmaantu.cl/', 'host': 'festivalpewmaantu.cl', 'img': 'festival-pewma-antu',
     'rubro': ('Folk festival · Chile', 'Festival de folclore · Chile'),
     'que': ('Program, team, gallery, a countdown to the next edition and WhatsApp contact, in Spanish and English.',
             'Programación, equipo, galería, cuenta regresiva a la próxima edición y contacto por WhatsApp, en español e inglés.'),
     'datos': (['Bilingual', 'Gallery', 'Countdown'], ['Bilingüe', 'Galería', 'Cuenta regresiva'])},
    {'nombre': 'Arte Costura', 'url': 'https://artecostura.cl/', 'host': 'artecostura.cl', 'img': 'arte-costura',
     'rubro': ('Clothing alterations · Las Condes', 'Arreglos de ropa · Las Condes'),
     'que': ("The alterations they do, pickup and delivery in Santiago's eastern side and a form that leaves the inquiry ready for WhatsApp.",
             'Los arreglos que hacen, retiro y entrega a domicilio en el sector oriente y un formulario que deja la consulta lista para WhatsApp.'),
     'datos': (['4.8 on Google', 'Home pickup', 'Quote builder'], ['4,8 en Google', 'Retiro a domicilio', 'Cotizador'])},
    {'nombre': 'Enmarcaciones Arte Fénix', 'url': 'https://enmarcacionesartefenix.cl/', 'host': 'enmarcacionesartefenix.cl', 'img': 'enmarcaciones-arte-fenix',
     'rubro': ('Picture framing · Las Condes', 'Enmarcación de cuadros · Las Condes'),
     'que': ('Custom framing and frame restoration, a gallery of work, videos from the workshop and frame quotes on WhatsApp.',
             'Enmarcación a medida y restauración de marcos, galería de trabajos, videos del taller y cotización del marco por WhatsApp.'),
     'datos': (['4.8 on Google', 'Gallery', 'Quote builder'], ['4,8 en Google', 'Galería', 'Cotizador'])},
    {'nombre': 'Grúas Pro Express', 'url': 'https://gruasproexpressamestica.cl/', 'host': 'gruasproexpressamestica.cl', 'img': 'gruas-pro-express',
     'rubro': ('24-hour tow truck · Recoleta', 'Grúa 24 horas · Recoleta'),
     'que': ('Videos of real tows, an on-site gallery, tips for when you break down and tow requests on WhatsApp.',
             'Videos de traslados reales, galería en terreno, consejos para cuando queda en pana y pedido de grúa por WhatsApp.'),
     'datos': (['4.9 on Google', 'Videos', '24/7 service'], ['4,9 en Google', 'Videos', 'Atención 24/7'])},
    {'nombre': 'Zona Bikers', 'url': 'https://zonabikers.cl/', 'host': 'zonabikers.cl', 'img': 'zona-bikers',
     'rubro': ('Motorcycle shop · Puente Alto', 'Taller de motos · Puente Alto'),
     'que': ('The shop’s services, how they work with clear estimates, bikes that came through and inquiries on WhatsApp.',
             'Servicios del taller, cómo trabajan con presupuestos claros, motos que pasaron por ahí y consulta por WhatsApp.'),
     'datos': (['All brands', 'Gallery', 'Quote builder'], ['Multimarca', 'Galería', 'Cotizador'])},
    {'nombre': 'Reparación de Espejos a Domicilio', 'url': 'https://reparacionespejos.cl/', 'host': 'reparacionespejos.cl', 'img': 'reparacion-espejos',
     'rubro': ('Mobile car mirror repair · La Cisterna', 'Espejos abatibles a domicilio · La Cisterna'),
     'que': ('Services by type of fault, photos of real jobs, the mobile workshop and quotes from a photo of the mirror on WhatsApp.',
             'Servicios según la falla, fotos de trabajos reales, el taller móvil y cotización con una foto del espejo por WhatsApp.'),
     'datos': (['5.0 on Google', 'Welcome video', 'Quote from a photo'], ['5,0 en Google', 'Video de bienvenida', 'Cotiza con foto'])},
    {'nombre': 'Pastelería Los Avellanos', 'url': 'https://www.pastelerialosavellanos.cl/', 'host': 'pastelerialosavellanos.cl', 'img': 'pasteleria-los-avellanos',
     'rubro': ('Bakery and pastry shop · Puente Alto', 'Amasandería y pastelería · Puente Alto'),
     'que': ('A gallery of custom cakes, every flavor on the inside and a quote builder that shows the price and leaves the order ready for WhatsApp.',
             'Galería de tortas a pedido, cada sabor por dentro y un cotizador que muestra el precio y deja el pedido listo para WhatsApp.'),
     'datos': (['16 flavors', 'Instant price', 'Gallery'], ['16 sabores', 'Precio al instante', 'Galería'])},
    {'nombre': 'Sucu Store', 'url': 'https://sucustore.cl/', 'host': 'sucustore.cl', 'img': 'sucu-store',
     'rubro': ('Succulents for events · Puente Alto', 'Suculentas para eventos · Puente Alto'),
     'que': ('A catalog with quantity pricing, plaster planters and a cart that builds the order for weddings, baptisms or companies.',
             'Catálogo con precios por cantidad, maceteros de yeso y un carrito que arma el pedido para matrimonios, bautizos o empresas.'),
     'datos': (['Order cart', 'Quantity pricing', 'Events'], ['Carrito de pedido', 'Precios por cantidad', 'Eventos'])},
]

# Nombres para la franja de clientes (mismo orden que sentry-code.cl)
FRANJA = ['Viva Sushi', 'Transportes Obelisco', 'Carla Ashly', 'Construcciones JM', 'Residencia Senior Wall',
          'Festival Pewma Antü', 'Arte Costura', 'Enmarcaciones Arte Fénix', 'Grúas Pro Express', 'Zona Bikers',
          'Reparación de Espejos', 'Pastelería Los Avellanos', 'Sucu Store']

# ============================================================================
# SERVICIOS  ('solo': 'es' = no aparece en inglés)
# valor/nota = (en, es). valor None en 'en' para la página web = precio USD pendiente.
# ============================================================================
DIBUJOS = {
    'web': '<svg class="dibujo d-web" viewBox="0 0 64 64" aria-hidden="true"><rect x="7" y="11" width="50" height="42" rx="5"/><path d="M7 21h50"/><path class="b1 cel" pathLength="1" d="M14 29h20"/><path class="b2" pathLength="1" d="M14 36h30"/><path class="b3" pathLength="1" d="M14 43h17"/><rect class="b4 caja r-oro" x="37" y="39.5" width="14" height="7" rx="3.5"/></svg>',
    'auto': '<svg class="dibujo d-auto" viewBox="0 0 64 64" aria-hidden="true"><path d="M14 16h24a8 8 0 0 1 0 16H26a8 8 0 0 0 0 16h24"/><path class="pulso oro" pathLength="1" d="M14 16h24a8 8 0 0 1 0 16H26a8 8 0 0 0 0 16h24"/><circle class="tapa" cx="12" cy="16" r="4.5"/><circle class="n2 caja tapa cel" cx="52" cy="48" r="4.5"/></svg>',
    'sistema': '<svg class="dibujo d-sistema" viewBox="0 0 64 64" aria-hidden="true"><rect x="7" y="9" width="50" height="46" rx="5"/><path d="M7 19h50"/><rect class="c c1 r-cel" x="14" y="36" width="7" height="12" rx="1.5"/><rect class="c c2 r-cel" x="24" y="30" width="7" height="18" rx="1.5"/><rect class="c c3 r-oro" x="34" y="26" width="7" height="22" rx="1.5"/><rect class="c c4 r-cel" x="44" y="33" width="7" height="15" rx="1.5"/></svg>',
    'pc': '<svg class="dibujo d-pc" viewBox="0 0 64 64" aria-hidden="true"><rect x="12" y="12" width="40" height="29" rx="3.5"/><path d="M5 47h54l-3 5H8z"/><path class="carga cel" pathLength="1" d="M20 33h24"/><path class="ok oro" pathLength="1" d="M24 26l6 6 11-12"/></svg>',
    'legal': '<svg class="dibujo d-legal" viewBox="0 0 64 64" aria-hidden="true"><path d="M14 7h23l11 11v39H14z"/><path d="M37 7v11h11"/><path d="M21 27h20M21 34h20M21 41h9"/><path class="rayo cel" d="M9 20h46"/><circle class="sello caja tapa oro" cx="45" cy="47" r="10"/><path class="ok oro" pathLength="1" d="M40.5 47l3.5 3.5 6-7"/></svg>',
    'bot': '<svg class="dibujo d-bot" viewBox="0 0 64 64" aria-hidden="true"><path d="M13 9h28a6 6 0 0 1 6 6v13a6 6 0 0 1-6 6H22l-9 7v-7a6 6 0 0 1-6-6V15a6 6 0 0 1 6-6z"/><circle class="p p1 r-cel" cx="19" cy="21.5" r="2.3"/><circle class="p p2 r-cel" cx="27" cy="21.5" r="2.3"/><circle class="p p3 r-cel" cx="35" cy="21.5" r="2.3"/><g class="resp"><rect class="oro" x="29" y="42" width="28" height="14" rx="7"/><path class="oro" d="M36 49h14"/></g></svg>',
    'google': '<svg class="dibujo d-google" viewBox="0 0 64 64" aria-hidden="true"><ellipse class="onda caja cel" cx="32" cy="52" rx="15" ry="5"/><g class="pin"><path class="tapa" d="M32 50s14-12.3 14-23a14 14 0 1 0-28 0c0 10.7 14 23 14 23z"/><circle class="oro" cx="32" cy="27" r="5"/></g></svg>',
    'tareas': '<svg class="dibujo d-tareas" viewBox="0 0 64 64" aria-hidden="true"><rect x="11" y="7" width="42" height="50" rx="5"/><rect x="18" y="16" width="9" height="9" rx="2"/><path d="M33 20.5h13"/><rect x="18" y="28" width="9" height="9" rx="2"/><path d="M33 32.5h13"/><rect x="18" y="40" width="9" height="9" rx="2"/><path d="M33 44.5h8"/><path class="t1 oro" pathLength="1" d="M20 20.5l2 2 3.5-4"/><path class="t2 oro" pathLength="1" d="M20 32.5l2 2 3.5-4"/><path class="t3 oro" pathLength="1" d="M20 44.5l2 2 3.5-4"/></svg>',
    'qr': '<svg class="dibujo d-tareas" viewBox="0 0 64 64" aria-hidden="true"><rect x="9" y="9" width="20" height="20" rx="2"/><rect x="35" y="9" width="20" height="20" rx="2"/><rect x="9" y="35" width="20" height="20" rx="2"/><rect class="oro" x="15" y="15" width="8" height="8"/><rect class="oro" x="41" y="15" width="8" height="8"/><rect class="oro" x="15" y="41" width="8" height="8"/><path class="t1 oro" pathLength="1" d="M37 37h6v6h-6zM49 37h6M37 49h6M49 49h6v6"/></svg>',
    'visitas': '<svg class="dibujo d-google" viewBox="0 0 64 64" aria-hidden="true"><rect x="8" y="10" width="48" height="36" rx="4"/><path d="M24 54h16M32 46v8"/><circle class="onda caja cel" cx="26" cy="26" r="7"/><circle class="oro" cx="38" cy="32" r="4"/><path class="tapa" d="M42 20l6 6-3 1 3 4-2 1-3-4-2 2z"/></svg>',
}

SERVICIOS = [
    {'dibujo': 'web', 'es_web': True,
     'titulo': ('Website', 'Página web'), 'nuevo': (None, None),
     'lema': ('Orders and bookings on WhatsApp', 'Pedidos y reservas por WhatsApp'),
     'que': ('With your brand, your photos and your menu or services. Includes hosting, your own domain for a year and 3 months of changes. You see it live before you pay.',
             'Con su marca, sus fotos y su carta o servicios. Incluye hosting, dominio propio por un año y 3 meses de cambios. La ve publicada antes de pagar.'),
     'valor': (None, '$80.000'), 'nota': ('one-time payment · optional maintenance US$29/month from month 4', 'CLP, pago único · mantención opcional $15.000/mes desde el cuarto mes'),
     'enlaces': [(('Ask for a demo', 'Pedir demo'), ("Hi, I'd like a website for my business", 'Hola, quiero una página web para mi negocio'))]},
    {'dibujo': 'auto',
     'titulo': ('Automations', 'Automatizaciones'), 'nuevo': (None, None),
     'lema': ('The repetitive stuff, handled on its own', 'Lo repetitivo, resuelto solo'),
     'que': ('An assistant that answers prices, hours and directions; a Google review plaque that works when a phone is held close to it; appointment requests with email confirmation.',
             'Asistente que responde precio, horario y cómo llegar; placa de reseñas de Google que se activa al acercar el teléfono; solicitud de hora con confirmación por correo.'),
     'valor': ('Quoted', 'Se cotiza'), 'nota': ('based on what you need', 'según lo que necesite'),
     'enlaces': [(('Get a quote', 'Cotizar'), ("Hi, I'd like to automate something in my business", 'Hola, quiero automatizar algo de mi negocio'))]},
    {'dibujo': 'sistema',
     'titulo': ('Custom systems', 'Sistemas a medida'), 'nuevo': (None, None),
     'lema': ('From the shop floor to the system', 'Del local al sistema'),
     'que': ('Dashboards, inventory, live orders or a full ERP, like NexERP, which I built myself. They run in the browser, on a computer or a phone.',
             'Paneles, inventario, pedidos en vivo o un ERP completo, como NexERP, que construí yo. Se usan desde el navegador del PC y del celular.'),
     'valor': ('Quoted', 'Referencial'), 'nota': ('based on the scope', '$400.000 a $1.500.000 · desde $50.000/mes'),
     'enlaces': [(('See NexERP', 'Ver NexERP'), 'https://nexerp-frontend-toy0.onrender.com'),
                 (('Get a quote', 'Cotizar'), ("Hi, I'd like a quote for a system for my business", 'Hola, quiero cotizar un sistema para mi negocio'))]},
    {'dibujo': 'pc', 'solo': 'es',
     'titulo': (None, 'Soporte de PC'), 'nuevo': (None, 'Nuevo · a domicilio'),
     'lema': (None, 'Su computador como nuevo'),
     'que': (None, 'Mantención, formateo y recuperación de la contraseña de su notebook o PC de escritorio. Voy a su domicilio en Santiago, sin recargo.'),
     'valor': (None, 'Desde $15.000'), 'nota': (None, 'mantención $25.000 · formateo $30.000'),
     'enlaces': [((None, 'Agendar'), (None, 'Hola, necesito soporte para mi computador a domicilio'))]},
    {'dibujo': 'legal', 'solo': 'es',
     'titulo': (None, 'Revisión legal de su página'), 'nuevo': (None, 'Nuevo · Ley 21.719'),
     'lema': (None, 'Lista antes del 15 de octubre de 2027'),
     'que': (None, 'Reviso política de privacidad, términos, consentimiento en los formularios, aviso de cookies y seguridad. Le entrego un informe con lo que falta y cómo dejarlo listo. También para páginas que no hice yo.'),
     'valor': (None, '$39.990'), 'nota': (None, 'pago único por página'),
     'enlaces': [((None, 'Pedir revisión'), (None, 'Hola, quiero la revisión legal de mi página ($39.990). Mi página es: '))]},
    {'dibujo': 'bot',
     'titulo': ('WhatsApp bot', 'Bot de WhatsApp'), 'nuevo': ('New', 'Nuevo'),
     'lema': ('Orders and bookings without being glued to your phone', 'Pedidos y reservas sin estar pegado al teléfono'),
     'que': ('It answers the usual questions, takes orders and books appointments on WhatsApp, and lets you know when someone needs to talk to you.',
             'Responde las preguntas de siempre, toma pedidos y agenda horas por WhatsApp, y le avisa cuando una persona necesita hablar con usted.'),
     'valor': ('Quoted', 'Se cotiza'), 'nota': ('based on message volume', 'según el volumen de mensajes'),
     'enlaces': [(('Get a quote', 'Cotizar'), ("Hi, I'd like a quote for a WhatsApp bot for my business", 'Hola, quiero cotizar un bot de WhatsApp para mi negocio'))]},
    {'dibujo': 'google',
     'titulo': ('Your business on Google', 'Su negocio en Google'), 'nuevo': ('New', 'Nuevo'),
     'lema': ('Be found when people search for you', 'Que lo encuentren cuando lo buscan'),
     'que': ('I set up your Google Business Profile in full, register your website in Google Search Console and get the review plaque ready so your customers can recommend you.',
             'Dejo su ficha de Google completa, su página inscrita en Google Search Console y la placa de reseñas lista para que sus clientes lo recomienden.'),
     'valor': ('Quoted', 'Se cotiza'), 'nota': ('based on what you already have', 'según lo que ya tenga'),
     'enlaces': [(('Get a quote', 'Cotizar'), ("Hi, I'd like my business to show up better on Google", 'Hola, quiero que mi negocio aparezca mejor en Google'))]},
    {'dibujo': 'tareas',
     'titulo': ('Automatic internal tasks', 'Tareas internas automáticas'), 'nuevo': ('New', 'Nuevo'),
     'lema': ('Fewer spreadsheets by hand', 'Menos planillas a mano'),
     'que': ('Daily checks, expenses, payments and reports filled in from your phone and sent to you by email as a PDF, ready to review or send to your accountant.',
             'Controles diarios, gastos, cobros y reportes que se llenan desde el celular y le llegan por correo en PDF, listos para revisar o mandar al contador.'),
     'valor': ('Quoted', 'Se cotiza'), 'nota': ('based on the process', 'según el proceso'),
     'enlaces': [(('Get a quote', 'Cotizar'), ("Hi, I'd like to automate a task in my business", 'Hola, quiero automatizar una tarea de mi negocio'))]},
    {'dibujo': 'qr',
     'titulo': ('Digital menu with QR code', 'Carta digital con QR'), 'nuevo': ('New', 'Nuevo'),
     'lema': ('Your menu on the phone, no PDF', 'Su carta en el celular, sin PDF'),
     'que': ('Customers scan the QR code on the table, see the menu with photos, build their order and call the waiter. You change prices and sold-out dishes from your phone, and the kitchen gets the orders on a screen.',
             'Sus clientes escanean el QR de la mesa y ven la carta con fotos, arman su pedido y llaman al garzón. Usted cambia precios y platos agotados desde su teléfono, y la cocina recibe los pedidos en una pantalla.'),
     'valor': ('Quoted', 'Se cotiza'), 'nota': ('based on the number of tables', 'según la cantidad de mesas'),
     'enlaces': [(('Get a quote', 'Cotizar'), ("Hi, I'd like a quote for the digital QR menu for my place", 'Hola, quiero cotizar la carta digital con QR para mi local'))]},
    {'dibujo': 'visitas',
     'titulo': ('Website visits report', 'Informe de visitas de su página'), 'nuevo': ('New', 'Nuevo'),
     'lema': ('Know what people do on your website', 'Saber qué hacen las personas en su página'),
     'que': ('I set up visit tracking on your website and every month I send you a simple report: how many people came in, from where, what they looked at, where they left and what to change to get more messages.',
             'Instalo la medición de visitas en su página y cada mes le entrego un informe simple: cuántas personas entraron, de dónde, qué miraron, dónde se fueron y qué cambiar para recibir más mensajes. Con aviso de privacidad según la Ley 21.719.'),
     'valor': ('First month free', 'Primer mes gratis'), 'nota': ('then monthly or yearly · quoted in your currency', 'después $10.000 al mes o $50.000 al año'),
     'enlaces': [(('Ask for the report', 'Pedir informe'), ("Hi, I'd like the visits report for my website", 'Hola, quiero el informe de visitas de mi página'))]},
]

# ============================================================================
# PREGUNTAS
# ============================================================================
PREGUNTAS = [
    {'en': ("What's the catch?", "There isn't one. I build the website with what your business already shows on Instagram or Google, so you can see it working. If you don't like it, you pay nothing and I take it down."),
     'es': ('¿Dónde está la trampa?', 'No hay. Armo la página con lo que su negocio ya muestra en Instagram o Google para que la vea funcionando. Si no le gusta, no paga nada y la doy de baja.')},
    {'en': ("What's included in the US$290?", 'Design with your brand, orders or bookings on WhatsApp, your own domain for one year, hosting and 3 months of changes. It is a one-time payment in US dollars.'),
     'es': ('¿Qué incluyen los $80.000?', 'El diseño con su marca, los pedidos o reservas por WhatsApp, el dominio por un año, el hosting y 3 meses de cambios. Es un pago único.')},
    {'en': ('How long does it take?', 'You get the first version in a few days. From there I adjust it with you until it looks the way you want.'),
     'es': ('¿Cuánto se demora?', 'La primera versión la tiene en pocos días. Desde ahí la ajusto con usted hasta que quede como la quiere.')},
    {'en': ('And after the 3 months?', 'The website keeps working. If you want to keep making changes or keep your Google Business Profile up to date, there is an optional monthly plan.'),
     'es': ('¿Y después de los 3 meses?', 'La página sigue funcionando. Si quiere seguir haciendo cambios o tener su ficha de Google al día, existe el plan mensual de $15.000, que es opcional.')},
    {'en': ('Do you work with businesses outside Chile?', "Yes. I'm based in Chile and build websites remotely, for businesses anywhere. We talk on WhatsApp or by email."),
     'es': ('¿Atiende fuera de Santiago?', 'Sí: las páginas web las hago a distancia, para todo Chile y también para otros países. El soporte de computadores a domicilio es en Santiago.')},
    {'en': ('Who are the clients shown here?', "They are real SENTRY-CODE clients in Chile. Warmwake is SENTRY-CODE's international studio: the same person and the same way of working."),
     'es': ('¿Quiénes son los clientes que aparecen aquí?', 'Son clientes reales de SENTRY-CODE en Chile. Warmwake es el estudio internacional de SENTRY-CODE: la misma persona y la misma forma de trabajar.')},
]

# ============================================================================
# Piezas que se arman con código
# ============================================================================
ICONO_SALE = '<svg aria-hidden="true"><use href="#i-sale"/></svg>'
ICONO_WA = '<svg aria-hidden="true"><use href="#i-wa"/></svg>'
COMENTARIO_USD = '<!-- PRECIO USD: pendiente de Agustín -->'


def i(par, lang):
    return par[IDIOMAS.index(lang)]


def ficha(lang):
    precio = PRECIO_WEB[lang]
    mant = MANTENCION[lang]
    if precio is None:
        bloque_precio = (f'{COMENTARIO_USD}\n          <p class="ficha-precio sin-monto"><strong>One-time payment</strong>'
                         f'<span>Quote in your currency</span></p>')
    else:
        moneda = MONEDA[lang]
        sub = ('Pago único' if lang == 'es' else 'One-time payment') + (f' · {moneda}' if moneda else '')
        bloque_precio = f'<p class="ficha-precio"><strong>{precio}</strong><span>{sub}</span></p>'
    if mant is None:
        opcional = 'Optional monthly maintenance, from month 4'
    elif lang == 'es':
        opcional = f'Mantención opcional: {mant} al mes, desde el 4.º mes'
    else:
        opcional = f'Optional maintenance: {mant} a month, from month 4'
    cotizar = ''
    if precio is None:
        cotizar = (f'\n          <a class="enlace ficha-cotizar" href="{wa(i(MENSAJES["plan_web"], lang))}" target="_blank" rel="noopener">'
                   f'Get a quote on WhatsApp{ICONO_SALE}</a>')
    return f'''<div class="ficha">
          {bloque_precio}
          <ul class="ficha-lista">
            <li>{TEXTOS["ficha_1"][IDIOMAS.index(lang)]}</li>
            <li>{TEXTOS["ficha_2"][IDIOMAS.index(lang)]}</li>
            <li class="opcional">{opcional}</li>
          </ul>{cotizar}
        </div>'''


def monto_web(lang):
    precio = PRECIO_WEB[lang]
    if precio is None:
        return f'{COMENTARIO_USD}\n          <p class="monto chico">One-time payment <span>quote in your currency</span></p>'
    sub = 'pago único' if lang == 'es' else 'one-time payment'
    if MONEDA[lang]:
        sub = f'{MONEDA[lang]} · {sub}'
    return f'<p class="monto">{precio} <span>{sub}</span></p>'


def monto_mensual(lang):
    mant = MANTENCION[lang]
    if mant is None:
        return f'{COMENTARIO_USD}\n            <p class="monto chico">Quoted <span>per month, from month 4</span></p>'
    sub = 'al mes, desde el 4.º mes' if lang == 'es' else 'a month, from month 4'
    return f'<p class="monto chico">{mant} <span>{sub}</span></p>'


def boton_plan_web(lang):
    if PRECIO_WEB[lang] is None:
        texto = 'Get a quote on WhatsApp'
    else:
        texto = 'Pedir mi demo' if lang == 'es' else 'Ask for my demo'
    return f'<a class="boton miel" href="{wa(i(MENSAJES["plan_web"], lang))}" target="_blank" rel="noopener">{ICONO_WA}{texto}</a>'


def barra_wa(lang):
    base = 'Pedir mi demo' if lang == 'es' else 'Ask for my demo'
    if PRECIO_WEB[lang]:
        return f'{base} · {PRECIO_WEB[lang]}'
    return base


def obras(lang, R):
    nueva = TEXTOS['nueva_pestana'][IDIOMAS.index(lang)]
    partes = []
    for o in OBRAS:
        datos = ''.join(f'<li>{d}</li>' for d in i(o['datos'], lang))
        vista = (f'<a class="obra-vista" href="{o["url"]}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">\n'
                 f'            <img class="pc" src="{R}assets/trabajos/{o["img"]}-pc.webp" width="1152" height="720" loading="lazy" decoding="async" alt="">\n'
                 f'            <img class="cel" src="{R}assets/trabajos/{o["img"]}.jpg" width="360" height="780" loading="lazy" decoding="async" alt="">\n'
                 f'          </a>')
        texto = (f'<h3>{o["nombre"]}</h3>\n'
                 f'          <p class="rubro">{i(o["rubro"], lang)}</p>\n'
                 f'          <p class="que">{i(o["que"], lang)}</p>\n'
                 f'          <ul class="datos">{datos}</ul>\n'
                 f'          <a class="enlace" href="{o["url"]}" target="_blank" rel="noopener">{o["host"]}<span class="solo-lector">{nueva}</span>{ICONO_SALE}</a>')
        if o.get('destacada'):
            partes.append(f'<article class="obra destacada">\n          {vista}\n          <div class="obra-texto">\n          {texto}\n          </div>\n        </article>')
        else:
            partes.append(f'<article class="obra">\n          {vista}\n          {texto}\n        </article>')
    return '\n        '.join(partes)


def pasos(lang):
    return '\n        '.join(
        f'<li><span class="num" aria-hidden="true">{n}</span><h3>{p[lang][0]}</h3><p>{p[lang][1]}</p></li>'
        for n, p in enumerate(PASOS, 1))


def servicios(lang):
    partes = []
    for s in SERVICIOS:
        if s.get('solo') and s['solo'] != lang:
            continue
        nuevo = i(s['nuevo'], lang)
        nuevo = f'<span class="nuevo">{nuevo}</span>' if nuevo else ''
        valor = i(s['valor'], lang)
        comentario = ''
        if valor is None:  # página web en inglés sin precio USD
            comentario = COMENTARIO_USD + '\n            '
            valor = 'Quoted'
            if PRECIO_WEB[lang]:
                valor = PRECIO_WEB[lang]
        elif s.get('es_web') and PRECIO_WEB[lang]:
            valor = PRECIO_WEB[lang]
        enlaces = []
        for rotulo, destino in s['enlaces']:
            href = destino if isinstance(destino, str) else wa(i(destino, lang))
            enlaces.append(f'<a class="enlace" href="{href}" target="_blank" rel="noopener">{i(rotulo, lang)}{ICONO_SALE}</a>')
        partes.append(f'''<li class="servicio">
          {DIBUJOS[s["dibujo"]]}
          <div>
            <h3>{i(s["titulo"], lang)}{nuevo}</h3>
            <p class="lema">{i(s["lema"], lang)}</p>
            <p class="que">{i(s["que"], lang)}</p>
          </div>
          <div class="servicio-precio">
            {comentario}<p class="valor">{valor}</p>
            <p class="nota">{i(s["nota"], lang)}</p>
            <div class="enlaces">{"".join(enlaces)}</div>
          </div>
        </li>''')
    return '\n        '.join(partes)


def preguntas(lang):
    return '\n        '.join(
        f'<details{" open" if n == 0 else ""}><summary>{p[lang][0]}</summary><p>{p[lang][1]}</p></details>'
        for n, p in enumerate(PREGUNTAS))


def franja():
    return ''.join(f'<li>{html.escape(n)}</li>' for n in FRANJA)


def json_ld(lang):
    url = DOMINIO + ('/' if lang == 'en' else '/es/')
    datos = {
        '@context': 'https://schema.org', '@type': 'ProfessionalService', 'name': 'Warmwake', 'url': url,
        'image': f'{DOMINIO}/assets/{"og-image.jpg" if lang == "en" else "og-image-es.jpg"}',
        'telephone': '+' + WA_NUMERO, 'email': CORREO, 'inLanguage': lang,
        'address': {'@type': 'PostalAddress', 'addressCountry': 'CL'},
        'parentOrganization': {'@type': 'Organization', 'name': 'SENTRY-CODE', 'url': 'https://sentry-code.cl/'},
        'founder': {'@type': 'Person', 'name': 'Agustín de la Guarda'},
    }
    if lang == 'es':
        datos['makesOffer'] = [{'@type': 'Offer', 'name': 'Página web para negocios', 'price': '80000', 'priceCurrency': 'CLP'}]
    else:
        datos['makesOffer'] = [{'@type': 'Offer', 'name': 'Website for small businesses', 'price': '290', 'priceCurrency': 'USD'}]
    return json.dumps(datos, ensure_ascii=False)


# ============================================================================
# PLANTILLA
# ============================================================================
PLANTILLA = r'''<!doctype html>
<html lang="[[html_lang]]">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Generado por construir.py: no editar a mano, se sobrescribe. -->
<title>[[title]]</title>
<meta name="description" content="[[description]]">
<link rel="canonical" href="[[canonical]]">
<link rel="alternate" hreflang="en" href="https://warmwake.com/">
<link rel="alternate" hreflang="es" href="https://warmwake.com/es/">
<link rel="alternate" hreflang="x-default" href="https://warmwake.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Warmwake">
<meta property="og:url" content="[[canonical]]">
<meta property="og:title" content="[[title]]">
<meta property="og:description" content="[[description]]">
<meta property="og:image" content="[[og_image]]">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="[[og_locale]]">
<meta property="og:locale:alternate" content="[[og_locale_alt]]">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="[[og_image]]">
<script type="application/ld+json">[[json_ld]]</script>
<meta name="theme-color" content="#f7f1e6">
<meta name="color-scheme" content="light">
<link rel="icon" type="image/png" sizes="32x32" href="[[R]]assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="[[R]]assets/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="[[R]]assets/apple-touch-icon.png">
<link rel="preload" href="[[R]]assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="[[R]]assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.classList.add('js')</script>
<style>
@font-face{font-family:"Fraunces";font-style:normal;font-weight:300 800;font-display:swap;src:url([[R]]assets/fonts/fraunces.woff2) format("woff2")}
@font-face{font-family:"Fraunces";font-style:italic;font-weight:300 800;font-display:swap;src:url([[R]]assets/fonts/fraunces-italic.woff2) format("woff2")}
@font-face{font-family:"DM Sans";font-style:normal;font-weight:300 800;font-display:swap;src:url([[R]]assets/fonts/dm-sans.woff2) format("woff2")}

:root{
  --fondo:#f7f1e6;--plano:#efe6d6;--papel:#fffaf1;
  --texto:#221a12;--suave:#65574a;
  --miel:#e3a23c;--miel-claro:#efb95f;--tinta-miel:#23170a;
  --ambar:#8f540d;--alba:#a8522f;
  --noche:#1b130d;--crema:#f4ead9;--crema-suave:#c9b9a6;
  --linea:rgba(34,26,18,.14);--linea-2:rgba(34,26,18,.3);
  --serif:"Fraunces","Iowan Old Style","Palatino Linotype",Georgia,serif;
  --sans:"DM Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --ancho:1200px;--margen:clamp(20px,4.4vw,44px);
  --retrato:52px;
  --salida:cubic-bezier(.16,1,.3,1);
}
*,*::before,*::after{box-sizing:border-box}
html{color-scheme:light;scroll-behavior:smooth;scroll-padding-top:84px;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fondo);color:var(--texto);font:400 1.0625rem/1.6 var(--sans);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;-webkit-tap-highlight-color:rgba(227,162,60,.3);overflow-x:clip}
::selection{background:var(--miel);color:var(--tinta-miel)}
img{display:block;max-width:100%;height:auto}
a{color:inherit}
h1,h2,h3{font-family:var(--serif);font-weight:500;margin:0;text-wrap:balance}
p{margin:0;text-wrap:pretty}
:focus-visible{outline:2px solid var(--ambar);outline-offset:3px}
.solo-lector{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.ancho{width:min(var(--ancho),100% - 2*var(--margen));margin-inline:auto}
.saltar{position:fixed;left:12px;top:-70px;z-index:50;background:var(--miel);color:var(--tinta-miel);padding:12px 16px;border-radius:10px;font-weight:700;transition:top .2s}
.saltar:focus{top:12px}

/* ---------- botones y enlaces ---------- */
.boton{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:0 26px;border-radius:999px;border:1px solid var(--linea-2);background:transparent;color:var(--texto);font:700 1rem/1 var(--sans);text-decoration:none;white-space:nowrap;transition:background-color .2s,border-color .2s,color .2s,transform .25s var(--salida)}
.boton svg{width:20px;height:20px;flex:none;fill:currentColor}
.boton svg.trazo,.enlace svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.boton:hover{border-color:var(--ambar);color:var(--ambar)}
.boton:active{transform:translateY(1px)}
.boton.miel{background:var(--miel);border-color:var(--miel);color:var(--tinta-miel)}
.boton.miel:hover{background:var(--miel-claro);border-color:var(--miel-claro);color:var(--tinta-miel);transform:translateY(-2px)}
.boton.chico{min-height:44px;padding:0 18px;font-size:.94rem}
.enlace{display:inline-flex;align-items:center;gap:8px;min-height:44px;font-weight:700;color:var(--ambar);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.28em;text-decoration-color:rgba(143,84,13,.45);transition:color .2s,text-decoration-color .2s}
.enlace:hover{color:var(--texto);text-decoration-color:currentColor}
.enlace svg{width:16px;height:16px;flex:none;transition:transform .25s var(--salida)}
.enlace:hover svg{transform:translate(2px,-2px)}

/* ---------- cabecera ---------- */
.cabecera{position:fixed;inset:0 0 auto 0;z-index:30;background:rgba(247,241,230,.95);border-bottom:1px solid var(--linea);transition:background-color .3s,border-color .3s}
.js .cabecera:not(.fija){background:transparent;border-bottom-color:transparent}
.cabecera .ancho{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px}
.marca{display:inline-flex;align-items:center;gap:9px;min-height:44px;text-decoration:none;white-space:nowrap;font:600 1.32rem/1 var(--serif);letter-spacing:-.01em;color:var(--texto)}
.marca svg{width:34px;height:34px;flex:none;margin-top:-4px}
.menu{display:flex;align-items:center;gap:clamp(14px,2.2vw,30px)}
.menu a:not(.boton){font-size:.95rem;font-weight:500;color:var(--suave);text-decoration:none;padding:12px 2px;transition:color .2s}
.menu a:not(.boton):hover{color:var(--texto)}
.menu .idioma{display:flex;align-items:center;font:700 .82rem/1 var(--sans);letter-spacing:.08em;color:var(--linea-2)}
.menu .idioma a{display:inline-flex;align-items:center;min-height:44px;padding:0 7px;color:var(--suave);text-decoration:none}
.menu .idioma a[aria-current]{color:var(--texto);text-decoration:underline;text-decoration-color:var(--miel);text-decoration-thickness:2px;text-underline-offset:.45em}

/* ---------- portada ---------- */
.portada{position:relative;overflow:hidden;display:flex;align-items:center;padding:96px 0 48px}
.portada::before{content:"";position:absolute;z-index:-1;right:-14%;bottom:-62%;width:min(1100px,95vw);aspect-ratio:1;border-radius:50%;background:radial-gradient(closest-side,rgba(227,162,60,.26),rgba(227,162,60,.08) 62%,rgba(227,162,60,0))}
.portada-rejilla{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(28px,4vw,64px);align-items:center}
.saludo{display:flex;align-items:center;gap:14px;font-size:1rem;color:var(--suave)}
.saludo strong{color:var(--texto);font-weight:700}
.retrato{flex:none;width:var(--retrato);height:var(--retrato);border-radius:50%;object-fit:cover;outline:2px solid var(--miel);outline-offset:3px}
.portada h1{margin-top:18px;font-size:clamp(2.4rem,3.9vw,3.7rem);line-height:1.03;letter-spacing:-.02em;font-weight:500}
.portada h1 em{display:block;font-style:italic;font-weight:400;color:var(--ambar)}
.oferta{font-size:clamp(1.08rem,1.35vw,1.22rem);line-height:1.5;color:#3d3126;max-width:33em;margin-top:18px}

.ficha{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center;gap:6px clamp(20px,2.4vw,30px);margin-top:24px;padding:18px clamp(18px,2vw,24px);border:1px solid var(--linea-2);border-radius:16px;background:var(--papel);max-width:34rem}
.ficha-precio{display:flex;flex-direction:column;padding-right:clamp(20px,2.4vw,30px);border-right:1px solid var(--linea)}
.ficha-precio strong{font:500 clamp(2.5rem,3.6vw,3.1rem)/1 var(--serif);letter-spacing:-.02em;color:var(--texto)}
.ficha-precio.sin-monto strong{max-width:6.5em;font-size:clamp(1.55rem,2.1vw,1.85rem);line-height:1.05}
.ficha-precio span{margin-top:6px;font-size:.86rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--ambar)}
.ficha-lista{list-style:none;margin:0;padding:0;display:grid;gap:5px;font-size:.98rem;line-height:1.4}
.ficha-lista li{position:relative;padding-left:24px}
.ficha-lista li::before{content:"";position:absolute;left:3px;top:.42em;width:10px;height:5px;border-left:2px solid var(--ambar);border-bottom:2px solid var(--ambar);transform:rotate(-45deg)}
.ficha-lista .opcional{color:var(--suave)}
.ficha-lista .opcional::before{border-color:var(--alba)}
.ficha-cotizar{grid-column:1/-1;justify-self:start;min-height:40px;margin-top:4px}
.acciones{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
.tambien{margin-top:14px;font-size:.96rem;color:var(--suave)}
.tambien a{color:var(--texto);text-underline-offset:.25em;text-decoration-color:var(--linea-2);transition:color .2s,text-decoration-color .2s}
.tambien a:hover{color:var(--ambar);text-decoration-color:currentColor}
.relacion{margin-top:6px;font-size:.9rem;color:var(--suave)}

.vitrina{position:relative;display:block;width:100%;max-width:620px;justify-self:end;padding:0 0 9% 0;text-decoration:none}
.navegador{display:block;border-radius:12px;border:1px solid var(--linea-2);background:var(--papel);overflow:hidden;box-shadow:0 34px 50px -32px rgba(60,38,12,.55);transition:transform .45s var(--salida)}
.navegador-barra{display:flex;align-items:center;gap:6px;padding:9px 12px;border-bottom:1px solid var(--linea)}
.navegador-barra i{width:9px;height:9px;border-radius:50%;background:#d9ccb8}
.navegador-barra span{display:flex;align-items:center;gap:8px;margin-left:10px;flex:1;min-width:0;padding:5px 12px;border-radius:999px;background:var(--plano);font-size:.8rem;font-weight:600;color:var(--suave);white-space:nowrap;overflow:hidden}
.navegador-barra span::before{content:"";flex:none;width:7px;height:7px;border-radius:50%;background:var(--miel)}
.navegador img{width:100%;aspect-ratio:1152/720;object-fit:cover}
.vitrina .cel{position:absolute;right:-2%;bottom:0;width:25%;aspect-ratio:360/780;object-fit:cover;border-radius:18px;border:5px solid #221a12;outline:1px solid var(--linea-2);background:#000;box-shadow:0 28px 48px -20px rgba(60,38,12,.6);transition:transform .45s var(--salida)}
.vitrina:hover .navegador{transform:translateY(-2px)}
.vitrina:hover .cel{transform:translateY(-8px)}

/* ---------- franja de clientes ---------- */
.prueba{border-block:1px solid var(--linea);padding:22px 0;background:var(--papel)}
.prueba .ancho{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px clamp(20px,3vw,40px)}
.prueba-cabeza{flex:none}
.prueba-titulo{font-family:var(--sans);font-size:.92rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--ambar)}
.prueba-nota{margin-top:2px;font-size:.88rem;color:var(--suave)}
.prueba-lista{flex:1 1 30rem;display:flex;flex-wrap:wrap;gap:6px 0;margin:0;padding:0;list-style:none;font:italic 400 clamp(1.08rem,1.45vw,1.25rem)/1.3 var(--serif);color:var(--texto)}
.prueba-lista li{white-space:nowrap}
.prueba-lista li:not(:last-child)::after{content:"·";margin:0 .55em;color:var(--alba);font-style:normal}

/* ---------- secciones ---------- */
.seccion{padding:clamp(72px,10vw,132px) 0}
.titulo{max-width:44rem}
.titulo h2,.faq h2{font-size:clamp(2.25rem,5.2vw,3.6rem);line-height:1.03;letter-spacing:-.02em}
.titulo p{margin-top:16px;color:var(--suave);font-size:1.1rem;max-width:36em}
.junto{white-space:nowrap}
.nuevo{font:700 .8rem/1 var(--sans);letter-spacing:.07em;text-transform:uppercase;color:var(--alba);margin-left:10px;vertical-align:.32em;white-space:nowrap}

/* ---------- trabajos ---------- */
.obras{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(48px,5vw,72px) clamp(24px,3vw,44px);margin-top:clamp(40px,6vw,72px)}
.obra-vista{position:relative;display:block;margin-bottom:30px}
.obra.destacada{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:0 clamp(28px,4vw,64px);align-items:center;padding-bottom:clamp(36px,4vw,56px);border-bottom:1px solid var(--linea)}
.obra.destacada .obra-vista{margin-bottom:22px}
.obra.destacada h3{font-size:clamp(2rem,3.4vw,2.8rem)}
.obra-vista .pc{width:100%;border-radius:10px;border:1px solid var(--linea);background:var(--plano);box-shadow:0 24px 40px -30px rgba(60,38,12,.5)}
.obra-vista .cel{position:absolute;right:5%;bottom:-22px;width:21%;border-radius:14px;border:4px solid #221a12;outline:1px solid var(--linea-2);background:#000;box-shadow:0 22px 40px -18px rgba(60,38,12,.6)}
.obra-vista .pc,.obra-vista .cel{transition:transform .9s var(--salida)}
.js .obra:not(.vista) .pc{transform:scale(.975)}
.js .obra:not(.vista) .cel{transform:translateY(30px)}
.obra-vista:hover .cel{transform:translateY(-8px)}
.obra h3{font-size:clamp(1.5rem,2vw,1.8rem);line-height:1.1;font-weight:600;letter-spacing:-.01em}
.rubro{margin-top:6px;font:italic 400 1.08rem/1.3 var(--serif);color:var(--suave)}
.obra .que{margin-top:12px;color:var(--suave);max-width:34em}
.datos{display:flex;flex-wrap:wrap;gap:2px 16px;margin:12px 0 0;padding:0;list-style:none;font-size:.94rem;font-weight:600}
.datos li{display:flex;align-items:center;gap:8px}
.datos li::before{content:"";flex:none;width:5px;height:5px;border-radius:50%;background:var(--miel)}
.obra .enlace{margin-top:8px}
.mas-obras{margin-top:clamp(40px,6vw,72px);padding-top:22px;border-top:1px solid var(--linea)}

/* ---------- quién soy ---------- */
.quien{background:var(--plano);border-block:1px solid var(--linea)}
.quien-rejilla{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(28px,6vw,96px);align-items:start}
.quien h2{font-size:clamp(2.1rem,4.4vw,3.3rem);line-height:1.05;letter-spacing:-.02em}
.carta p{font:400 clamp(1.22rem,2vw,1.5rem)/1.45 var(--serif)}
.carta p+p{margin-top:.9em}
.carta .aparte{font:400 1.02rem/1.55 var(--sans);color:var(--suave);padding-top:.9em;border-top:1px solid var(--linea)}
.carta .firma{display:flex;align-items:center;gap:14px;margin-top:1.3em;font:italic 400 2.2rem/1 var(--serif);color:var(--ambar)}
.firma img{width:56px;height:56px;border-radius:50%;object-fit:cover}

/* ---------- servicios ---------- */
.servicios{list-style:none;margin:clamp(36px,5vw,64px) 0 0;padding:0;border-bottom:1px solid var(--linea)}
.servicio{display:grid;grid-template-columns:76px minmax(0,1fr) minmax(0,300px);gap:8px clamp(20px,3vw,44px);align-items:start;padding:30px 0;border-top:1px solid var(--linea)}
.servicio h3{font-size:clamp(1.55rem,2.4vw,1.95rem);line-height:1.1;font-weight:600;letter-spacing:-.01em}
.lema{margin-top:4px;font:italic 400 1.12rem/1.3 var(--serif);color:var(--suave)}
.servicio .que{margin-top:10px;color:var(--suave);max-width:38em}
.valor{font:500 clamp(1.6rem,2.4vw,2rem)/1.05 var(--serif)}
.nota{margin-top:6px;font-size:.94rem;color:var(--suave)}
.enlaces{display:flex;flex-wrap:wrap;gap:0 22px;margin-top:6px}

.dibujo{width:68px;height:68px;overflow:visible;color:#8b7b6a;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.dibujo [pathLength]{stroke-dasharray:1 1.5;stroke-dashoffset:0}
.dibujo .oro{stroke:var(--miel)}
.dibujo .cel{stroke:var(--alba)}
.dibujo .r-oro{fill:var(--miel);stroke:none}
.dibujo .r-cel{fill:var(--alba);stroke:none}
.dibujo .tapa{fill:var(--fondo)}
.dibujo .caja{transform-box:fill-box;transform-origin:center}
.servicio.fuera .dibujo *{animation-play-state:paused}
@keyframes d-traza{0%{stroke-dashoffset:1.25}16%,84%{stroke-dashoffset:0}96%,100%{stroke-dashoffset:1.25}}
@keyframes d-brota{0%{transform:scale(0)}12%{transform:scale(1.14)}18%,82%{transform:scale(1)}94%,100%{transform:scale(0)}}
.d-web .b1{animation:d-traza 6s infinite both}
.d-web .b2{animation:d-traza 6s .35s infinite both}
.d-web .b3{animation:d-traza 6s .7s infinite both}
.d-web .b4{animation:d-brota 6s 1.05s infinite both}
.d-auto .pulso{stroke-dasharray:.18 1.5;stroke-dashoffset:-.41;animation:d-corre 3.4s linear infinite}
.d-auto .n2{animation:d-late 3.4s infinite}
@keyframes d-corre{0%{stroke-dashoffset:.3}100%{stroke-dashoffset:-1.05}}
@keyframes d-late{0%,76%,100%{transform:scale(1)}86%{transform:scale(1.45)}}
.d-sistema .c{transform-box:fill-box;transform-origin:50% 100%;animation:d-sube 3.6s ease-in-out infinite alternate}
.d-sistema .c2{animation-duration:4.4s;animation-delay:-1.2s}
.d-sistema .c3{animation-duration:3.1s;animation-delay:-2.1s}
.d-sistema .c4{animation-duration:5s;animation-delay:-.6s}
@keyframes d-sube{from{transform:scaleY(.35)}to{transform:scaleY(1)}}
.d-pc .carga{opacity:0;animation:d-carga 6s infinite}
.d-pc .ok{animation:d-ok 6s infinite}
@keyframes d-carga{0%{opacity:1;stroke-dashoffset:1.25}44%{opacity:1;stroke-dashoffset:0}52%,100%{opacity:0;stroke-dashoffset:0}}
@keyframes d-ok{0%,54%{stroke-dashoffset:1.25}68%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:1.25}}
.d-legal .rayo{opacity:0;animation:d-rayo 6.5s infinite}
.d-legal .sello{animation:d-sello 6.5s infinite}
.d-legal .ok{animation:d-ok2 6.5s infinite}
@keyframes d-rayo{0%{opacity:0;transform:translateY(0)}6%,44%{opacity:1}50%,100%{opacity:0;transform:translateY(30px)}}
@keyframes d-sello{0%,50%{transform:scale(0)}60%{transform:scale(1.1)}66%,92%{transform:scale(1)}100%{transform:scale(0)}}
@keyframes d-ok2{0%,62%{stroke-dashoffset:1.25}76%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:1.25}}
.d-bot .p{transform-box:fill-box;animation:d-salta 4.8s infinite}
.d-bot .p2{animation-delay:.16s}
.d-bot .p3{animation-delay:.32s}
.d-bot .resp{transform-box:fill-box;transform-origin:100% 100%;animation:d-resp 4.8s infinite}
@keyframes d-salta{0%,12%,24%,36%,48%,100%{transform:none}6%,18%,30%,42%{transform:translateY(-3.5px)}}
@keyframes d-resp{0%,54%{transform:scale(0)}62%{transform:scale(1.08)}68%,92%{transform:scale(1)}100%{transform:scale(0)}}
.d-google .pin{animation:d-cae 4.4s infinite}
.d-google .onda{opacity:.55;animation:d-onda 4.4s infinite}
@keyframes d-cae{0%{transform:translateY(-14px);opacity:0}10%{opacity:1}24%{transform:translateY(0)}30%{transform:translateY(-3px)}36%,90%{transform:none;opacity:1}100%{transform:translateY(-14px);opacity:0}}
@keyframes d-onda{0%,22%{transform:scale(.2);opacity:0}26%{opacity:.9}62%,100%{transform:scale(1.2);opacity:0}}
.d-tareas .t1{animation:d-tic 6.4s infinite both}
.d-tareas .t2{animation:d-tic 6.4s .9s infinite both}
.d-tareas .t3{animation:d-tic 6.4s 1.8s infinite both}
@keyframes d-tic{0%,6%{stroke-dashoffset:1.25}16%,80%{stroke-dashoffset:0}90%,100%{stroke-dashoffset:1.25}}

/* ---------- cómo trabajo ---------- */
.pasos{--avance:1;position:relative;list-style:none;margin:clamp(40px,5vw,64px) 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 clamp(20px,3vw,40px)}
.pasos::before,.pasos::after{content:"";position:absolute;left:0;right:0;top:0;height:1px;background:var(--linea)}
.pasos::after{top:-.5px;height:2px;background:var(--miel);transform-origin:0 50%;transform:scaleX(var(--avance))}
.pasos li{position:relative;padding-top:26px}
.pasos li::before{content:"";position:absolute;z-index:1;left:0;top:-5px;width:11px;height:11px;border-radius:50%;background:var(--fondo);border:2px solid var(--miel)}
.pasos .num{display:block;font:italic 400 3.4rem/1 var(--serif);color:var(--ambar)}
.pasos h3{margin-top:10px;font-size:1.5rem;line-height:1.12;font-weight:600;letter-spacing:-.01em}
.pasos p{margin-top:10px;color:var(--suave);font-size:1rem}
.garantia{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:20px 32px;margin-top:clamp(36px,5vw,60px);padding-top:28px;border-top:1px solid var(--linea)}
.garantia p{font:500 clamp(1.7rem,3.6vw,2.6rem)/1.05 var(--serif);letter-spacing:-.015em}
.garantia em{font-style:italic;font-weight:400;color:var(--ambar)}

/* ---------- precios ---------- */
.precios{background:var(--plano);border-block:1px solid var(--linea)}
.planes{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:clamp(28px,4vw,64px);align-items:start;margin-top:clamp(36px,5vw,60px)}
.plan.principal{background:var(--papel);border:1px solid var(--linea-2);border-radius:20px;padding:clamp(24px,3.4vw,44px)}
.plan h3{font-size:clamp(1.6rem,2.4vw,2rem);line-height:1.1;font-weight:600;letter-spacing:-.01em}
.plan .para{margin-top:6px;color:var(--suave)}
.monto{margin-top:18px;font:500 clamp(3.4rem,7vw,5.2rem)/1 var(--serif);letter-spacing:-.02em}
.monto span{display:block;margin-top:8px;font:600 1rem/1.4 var(--sans);letter-spacing:0;color:var(--suave)}
.monto.chico{font-size:clamp(2rem,3.4vw,2.6rem)}
.incluye{list-style:none;margin:22px 0 24px;padding:0;display:grid;gap:10px}
.incluye li{position:relative;padding-left:28px}
.incluye li::before{content:"";position:absolute;left:4px;top:.5em;width:11px;height:6px;border-left:2px solid var(--ambar);border-bottom:2px solid var(--ambar);transform:rotate(-45deg)}
.planes-lado .plan{padding-bottom:26px}
.planes-lado .plan+.plan{border-top:1px solid var(--linea);padding-top:30px}
.planes-lado .incluye{margin-bottom:12px}
.letra{margin-top:36px;color:var(--suave)}
.letra a{color:var(--ambar);font-weight:700;text-underline-offset:.25em}

/* ---------- preguntas ---------- */
.faq{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:clamp(24px,6vw,96px);align-items:start}
.faq h2{position:sticky;top:104px}
.faq-lista{border-bottom:1px solid var(--linea)}
.faq details{border-top:1px solid var(--linea)}
.faq summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:22px 0;font:500 clamp(1.25rem,2vw,1.55rem)/1.2 var(--serif);transition:color .2s}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"";flex:none;width:18px;height:18px;background:linear-gradient(var(--ambar),var(--ambar)) center/100% 2px no-repeat,linear-gradient(var(--ambar),var(--ambar)) center/2px 100% no-repeat;transition:transform .3s var(--salida)}
.faq details[open] summary::after{transform:rotate(45deg)}
.faq summary:hover{color:var(--ambar)}
.faq details p{padding:0 0 24px;color:var(--suave);max-width:40em}

/* ---------- cierre: amanece ---------- */
.cierre{position:relative;overflow:hidden;padding:clamp(64px,9vw,110px) 0 0;text-align:center;background:var(--noche);color:var(--crema)}
.cierre-centro{display:flex;flex-direction:column;align-items:center}
.amanecer{width:min(300px,70vw);height:auto;overflow:visible}
.amanecer .disco,.amanecer .rayos,.amanecer .estela{transition:transform 1.8s var(--salida),opacity 1.4s ease}
.js .cierre:not(.amanece) .disco{transform:translateY(66px)}
.js .cierre:not(.amanece) .rayos{opacity:0;transform:translateY(20px)}
.js .cierre:not(.amanece) .estela{opacity:0}
.amanecer .rayos{transition-delay:.5s}
.amanecer .e2{transition-delay:.7s}
.amanecer .e3{transition-delay:.9s}
.cierre h2{margin-top:18px;font-size:clamp(2.4rem,6vw,4.2rem);line-height:1;letter-spacing:-.02em}
.cierre-centro>p{margin-top:16px;color:var(--crema-suave);font-size:1.1rem;max-width:34em}
.cierre .acciones{justify-content:center;margin-top:28px}
.cierre-centro>.contacto{display:flex;flex-wrap:wrap;justify-content:center;gap:0 26px;margin-top:14px;font-size:1rem}
.contacto a{display:inline-flex;align-items:center;min-height:44px;color:var(--crema);text-underline-offset:.25em;text-decoration-color:rgba(244,234,217,.35)}
.contacto a:hover{color:var(--miel-claro)}
.cierre :focus-visible{outline-color:var(--miel)}
.gigante{margin:clamp(40px,7vw,90px) 0 0;padding-bottom:.1em;font:500 clamp(2.8rem,15.4vw,17rem)/.84 var(--serif);letter-spacing:-.03em;white-space:nowrap;color:var(--miel)}

/* ---------- pie ---------- */
.pie{background:var(--noche);border-top:1px solid rgba(244,234,217,.14);padding:20px 0 30px;font-size:.94rem;color:var(--crema-suave)}
.pie .ancho{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 28px}
.pie nav{display:flex;flex-wrap:wrap;gap:0 20px}
.pie a{display:inline-flex;align-items:center;min-height:44px;color:var(--crema-suave);text-underline-offset:.25em;text-decoration-color:rgba(244,234,217,.3)}
.pie a:hover{color:var(--crema)}
.pie :focus-visible{outline-color:var(--miel)}

.barra-wa{display:none}

/* ---------- computador ---------- */
@media (min-width:900px){
  .portada{min-height:calc(100vh - 70px);min-height:calc(100svh - 70px)}
}
@media (min-width:900px) and (max-width:1099px){
  .obras{grid-template-columns:repeat(2,minmax(0,1fr))}
  .menu{gap:14px}
}

/* ---------- celular y tableta ---------- */
@media (max-width:899px){
  :root{--retrato:46px}
  .menu>a:not(.boton){display:none}
  .menu{gap:6px}
  .menu .idioma{margin-right:4px}
  .portada{padding:84px 0 36px}
  .portada::before{right:-60%;bottom:-30%;width:150vw}
  .portada-rejilla{grid-template-columns:minmax(0,1fr);gap:40px}
  .portada h1{margin-top:18px;font-size:clamp(2.3rem,10.2vw,3.6rem);line-height:1.03}
  .oferta{margin-top:14px}
  .ficha{grid-template-columns:minmax(0,1fr);margin-top:20px;padding:16px 18px}
  .ficha-precio{flex-direction:row;align-items:baseline;flex-wrap:wrap;gap:4px 12px;padding:0 0 12px;margin-bottom:6px;border-right:0;border-bottom:1px solid var(--linea)}
  .ficha-precio.sin-monto strong{max-width:none}
  .ficha-precio span{margin-top:0}
  .ficha-lista{font-size:.94rem}
  .vitrina{justify-self:stretch;max-width:560px;padding-bottom:12%}
  .vitrina .cel{right:0;width:27%}
  .acciones .boton{flex:1 1 auto;padding:0 16px;gap:8px;font-size:.97rem}
  .cierre .acciones .boton{flex:0 1 auto}
  .prueba .ancho{display:block}
  .prueba-lista{margin-top:10px}
  .obras{grid-template-columns:minmax(0,1fr)}
  .obra.destacada{display:block}
  .barra-wa{display:flex;position:fixed;z-index:40;left:0;right:0;bottom:0;padding:10px var(--margen) calc(10px + env(safe-area-inset-bottom,0px));background:rgba(247,241,230,.97);border-top:1px solid var(--linea);transform:translateY(110%);visibility:hidden;transition:transform .35s var(--salida),visibility 0s .35s}
  .barra-wa.visible{transform:none;visibility:visible;transition:transform .35s var(--salida),visibility 0s}
  .barra-wa .boton{flex:1}
  .pie{padding-bottom:calc(96px + env(safe-area-inset-bottom,0px))}
  .quien-rejilla,.planes,.faq{grid-template-columns:1fr}
  .faq h2{position:static}
  .servicio{grid-template-columns:54px minmax(0,1fr);gap:0 14px;padding:26px 0}
  .servicio>div:not(.servicio-precio){display:contents}
  .dibujo{width:54px;height:54px;grid-row:1/3;align-self:center}
  .servicio h3,.servicio .lema{grid-column:2}
  .servicio h3{align-self:end}
  .servicio h3 .nuevo{display:block;margin:7px 0 0}
  .servicio .lema{align-self:start}
  .servicio .que,.servicio-precio{grid-column:1/-1}
  .servicio .que{margin-top:14px}
  .servicio-precio{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 14px;align-items:baseline;margin-top:14px}
  .servicio-precio .nota{margin-top:0}
  .servicio-precio .enlaces{grid-column:1/-1}
  .pasos{grid-template-columns:1fr;gap:0;padding-left:32px}
  .pasos::before,.pasos::after{left:5px;right:auto;top:0;bottom:0;width:1px;height:auto}
  .pasos::after{left:4.5px;top:0;width:2px;height:auto;transform-origin:50% 0;transform:scaleY(var(--avance))}
  .pasos li{padding:0 0 34px}
  .pasos li:last-child{padding-bottom:6px}
  .pasos li::before{left:-32px;top:16px}
  .garantia .boton{flex:1 1 auto}
}
@media (max-width:520px){
  .menu .boton.chico{width:44px;padding:0;gap:0}
  .menu .boton.chico svg{width:22px;height:22px}
  .wa-texto{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
}
@media (max-width:340px){
  .marca{font-size:1.15rem}
  .marca svg{width:30px;height:30px}
}

@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  .dibujo *{animation:none!important}
  .boton,.enlace svg,.obra-vista .pc,.obra-vista .cel,.faq summary::after,.navegador,.vitrina .cel,.barra-wa,.amanecer *{transition:none!important}
  .js .obra:not(.vista) .pc,.js .obra:not(.vista) .cel,.obra-vista:hover .cel,.boton.miel:hover,.vitrina:hover .navegador,.vitrina:hover .cel,.js .cierre:not(.amanece) .disco,.js .cierre:not(.amanece) .rayos{transform:none}
  .js .cierre:not(.amanece) .rayos,.js .cierre:not(.amanece) .estela{opacity:1}
}
</style>
</head>
<body>
<a class="saltar" href="#contenido">[[saltar]]</a>

<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="sol" viewBox="0 0 32 32"><path d="M8 20a8 8 0 0 1 16 0z" fill="#e3a23c"/><path d="M16 9V6M23.8 12.2l2.1-2.1M8.2 12.2l-2.1-2.1" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M3 20h26" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M9 24.5h14M12.5 28.5h7" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/></symbol>
  <symbol id="i-wa" viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3Z"/></symbol>
  <symbol id="i-sale" viewBox="0 0 16 16"><path d="M4.5 11.5l7-7M5.5 4.5h6v6"/></symbol>
  <symbol id="i-baja" viewBox="0 0 16 16"><path d="M8 2.5v11M3.5 9 8 13.5 12.5 9"/></symbol>
</svg>

<header class="cabecera">
  <div class="ancho">
    <a class="marca" href="#top" aria-label="[[marca_aria]]"><svg aria-hidden="true"><use href="#sol"/></svg>Warmwake</a>
    <nav class="menu" aria-label="[[nav_aria]]">
      <a href="#work">[[nav_work]]</a>
      <a href="#how">[[nav_how]]</a>
      <a href="#pricing">[[nav_pricing]]</a>
      <a href="#services">[[nav_services]]</a>
      <a href="#faq">[[nav_faq]]</a>
      <span class="idioma" role="group" aria-label="[[idioma_aria]]">[[idioma]]</span>
      <a class="boton miel chico" href="[[wa_hola]]" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg><span class="wa-texto">WhatsApp</span></a>
    </nav>
  </div>
</header>

<main id="contenido">

  <section class="portada" id="top">
    <div class="ancho portada-rejilla">
      <div class="portada-texto">
        <p class="saludo"><img class="retrato" src="[[R]]assets/agustin.jpg" width="577" height="577" alt="" fetchpriority="high"><span>[[saludo]]</span></p>
        <h1>[[h1]]</h1>
        <p class="oferta">[[oferta]]</p>
        [[ficha]]
        <div class="acciones">
          <a class="boton miel" href="[[wa_demo]]" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg>[[btn_demo]]</a>
          <a class="boton" href="#work">[[btn_ver]]<svg class="trazo" aria-hidden="true"><use href="#i-baja"/></svg></a>
        </div>
        <p class="tambien">[[tambien]]</p>
        <p class="relacion">[[relacion]]</p>
      </div>
      <a class="vitrina" href="https://carlaashly.cl/" target="_blank" rel="noopener" aria-label="[[vitrina_aria]]">
        <span class="navegador" aria-hidden="true">
          <span class="navegador-barra"><i></i><i></i><i></i><span>carlaashly.cl</span></span>
          <img src="[[R]]assets/trabajos/carla-ashly-pc.webp" width="1152" height="720" decoding="async" alt="">
        </span>
        <img class="cel" src="[[R]]assets/trabajos/carla-ashly.jpg" width="360" height="780" decoding="async" alt="">
      </a>
    </div>
  </section>

  <section class="prueba" aria-label="[[prueba_aria]]">
    <div class="ancho">
      <div class="prueba-cabeza">
        <h2 class="prueba-titulo">[[prueba_titulo]]</h2>
        <p class="prueba-nota">[[prueba_nota]]</p>
      </div>
      <ul class="prueba-lista">[[franja]]</ul>
    </div>
  </section>

  <section class="seccion" id="work">
    <div class="ancho">
      <div class="titulo">
        <h2>[[work_h2]]</h2>
        <p>[[work_p]]</p>
      </div>
      <div class="obras">
        [[obras]]
      </div>
      <p class="mas-obras"><a class="enlace" href="https://sentry-code.cl/trabajos/" target="_blank" rel="noopener">[[mas_obras]]<svg aria-hidden="true"><use href="#i-sale"/></svg></a></p>
    </div>
  </section>

  <section class="seccion quien" id="about">
    <div class="ancho quien-rejilla">
      <h2>[[about_h2]]</h2>
      <div class="carta">
        <p>[[about_1]]</p>
        <p>[[about_2]]</p>
        <p class="aparte">[[about_3]]</p>
        <p class="firma"><img src="[[R]]assets/agustin.jpg" width="200" height="200" loading="lazy" decoding="async" alt="">Agustín</p>
      </div>
    </div>
  </section>

  <section class="seccion" id="how">
    <div class="ancho">
      <div class="titulo">
        <h2>[[how_h2]]</h2>
        <p>[[how_p]]</p>
      </div>
      <ol class="pasos">
        [[pasos]]
      </ol>
      <div class="garantia">
        <p>[[garantia]]</p>
        <a class="boton miel" href="[[wa_demo]]" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg>[[btn_garantia]]</a>
      </div>
    </div>
  </section>

  <section class="seccion precios" id="pricing">
    <div class="ancho">
      <div class="titulo">
        <h2>[[pricing_h2]]</h2>
        <p>[[pricing_p]]</p>
      </div>
      <div class="planes">
        <article class="plan principal">
          <h3>[[plan_web]]</h3>
          <p class="para">[[plan_web_para]]</p>
          [[monto_web]]
          <ul class="incluye">
            <li>[[plan_web_1]]</li>
            <li>[[plan_web_2]]</li>
            <li>[[plan_web_3]]</li>
            <li>[[plan_web_4]]</li>
          </ul>
          [[boton_plan_web]]
        </article>
        <div class="planes-lado">
          <article class="plan">
            <h3>[[plan_pres]]</h3>
            <p class="para">[[plan_pres_para]]</p>
            <p class="monto chico">[[plan_pres_monto]]</p>
            <ul class="incluye">
              <li>[[plan_pres_1]]</li>
              <li>[[plan_pres_2]]</li>
              <li>[[plan_pres_3]]</li>
              <li>[[plan_pres_4]]</li>
            </ul>
            <a class="enlace" href="[[wa_presencia]]" target="_blank" rel="noopener">[[plan_pres_btn]]<svg aria-hidden="true"><use href="#i-sale"/></svg></a>
          </article>
          <article class="plan">
            <h3>[[plan_mes]]</h3>
            <p class="para">[[plan_mes_para]]</p>
            [[monto_mensual]]
            <ul class="incluye">
              <li>[[plan_mes_1]]</li>
              <li>[[plan_mes_2]]</li>
              <li>[[plan_mes_3]]</li>
              <li>[[plan_mes_4]]</li>
            </ul>
            <a class="enlace" href="[[wa_mensual]]" target="_blank" rel="noopener">[[plan_mes_btn]]<svg aria-hidden="true"><use href="#i-sale"/></svg></a>
          </article>
        </div>
      </div>
      <p class="letra">[[letra]]</p>
    </div>
  </section>

  <section class="seccion" id="services">
    <div class="ancho">
      <div class="titulo">
        <h2>[[services_h2]]</h2>
        <p>[[services_p]]</p>
      </div>
      <ul class="servicios">
        [[servicios]]
      </ul>
    </div>
  </section>

  <section class="seccion" id="faq">
    <div class="ancho faq">
      <h2>[[faq_h2]]</h2>
      <div class="faq-lista">
        [[preguntas]]
      </div>
    </div>
  </section>

  <section class="cierre" id="contact">
    <div class="ancho cierre-centro">
      <svg class="amanecer" viewBox="0 0 320 190" aria-hidden="true" focusable="false">
        <defs><clipPath id="sobre-el-horizonte"><rect x="0" y="0" width="320" height="130"/></clipPath></defs>
        <g class="rayos" stroke="#efb95f" stroke-width="3.5" stroke-linecap="round"><path d="M160 50V32M200 60.7l9-15.6M120 60.7l-9-15.6M229.3 90l15.6-9M90.7 90l-15.6-9"/></g>
        <g clip-path="url(#sobre-el-horizonte)"><circle class="disco" cx="160" cy="130" r="64" fill="#e3a23c"/></g>
        <path d="M22 130h276" stroke="#f4ead9" stroke-width="2.5" stroke-linecap="round"/>
        <g stroke="#e3a23c" stroke-width="3.5" stroke-linecap="round"><path class="estela e1" d="M104 149h112"/><path class="estela e2" d="M128 166h64"/><path class="estela e3" d="M149 183h22"/></g>
      </svg>
      <h2>[[cierre_h2]]</h2>
      <p>[[cierre_p]]</p>
      <div class="acciones">
        <a class="boton miel" href="[[wa_hola]]" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg>[[btn_cierre]]</a>
      </div>
      <p class="contacto"><a href="tel:+56974479565">+56 9 7447 9565</a><a href="mailto:contacto@sentry-code.cl">contacto@sentry-code.cl</a></p>
    </div>
    <p class="gigante" aria-hidden="true">Warmwake</p>
  </section>
</main>

<footer class="pie">
  <div class="ancho">
    <p>[[pie]]</p>
    <nav aria-label="[[pie_aria]]">
      <a href="https://sentry-code.cl/" target="_blank" rel="noopener">[[pie_sentry]]</a>
      [[pie_idioma]]
      <a href="mailto:contacto@sentry-code.cl">contacto@sentry-code.cl</a>
    </nav>
  </div>
</footer>

<div class="barra-wa" id="barra-wa">
  <a class="boton miel" href="[[wa_demo]]" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg>[[barra_wa]]</a>
</div>

<script>
(() => {
  const d = document
  const quieto = matchMedia('(prefers-reduced-motion: reduce)')

  // La cabecera se vuelve sólida al bajar, y la línea de los cuatro pasos se dibuja con el scroll.
  const cabecera = d.querySelector('.cabecera')
  const pasos = d.querySelector('.pasos')
  let pedido = false
  const alDesplazar = () => {
    pedido = false
    cabecera.classList.toggle('fija', scrollY > 24)
    if (quieto.matches) { pasos.style.removeProperty('--avance'); return }
    const r = pasos.getBoundingClientRect()
    const tramo = Math.max(1, Math.min(r.height, innerHeight * 0.6))
    const k = Math.min(1, Math.max(0, (innerHeight * 0.82 - r.top) / tramo))
    pasos.style.setProperty('--avance', k.toFixed(3))
  }
  addEventListener('scroll', () => { if (!pedido) { pedido = true; requestAnimationFrame(alDesplazar) } }, { passive: true })
  addEventListener('resize', alDesplazar)
  quieto.addEventListener('change', alDesplazar)
  alDesplazar()

  // Los dibujos de los servicios solo se mueven mientras se ven; las capturas se asientan al aparecer;
  // el sol del cierre sale cuando el cierre entra en pantalla.
  const obras = d.querySelectorAll('.obra')
  const cierre = d.getElementById('contact')
  if ('IntersectionObserver' in window) {
    const dibujos = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('fuera', !e.isIntersecting)), { rootMargin: '60px' })
    d.querySelectorAll('.servicio').forEach((el) => dibujos.observe(el))
    const asentar = new IntersectionObserver((es, o) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('vista'); o.unobserve(e.target) }
    }), { threshold: 0.18 })
    obras.forEach((el) => asentar.observe(el))
    const amanecer = new IntersectionObserver((es, o) => es.forEach((e) => {
      if (e.isIntersecting) { cierre.classList.add('amanece'); o.disconnect() }
    }), { threshold: 0.3 })
    amanecer.observe(cierre)
  } else {
    obras.forEach((el) => el.classList.add('vista'))
    cierre.classList.add('amanece')
  }

  // Botón fijo de WhatsApp en el celular: aparece al dejar atrás los botones de la portada
  // y se esconde al llegar al cierre, que tiene los suyos.
  const barra = d.getElementById('barra-wa')
  const botonesPortada = d.querySelector('.portada .acciones')
  if (barra && botonesPortada && cierre && 'IntersectionObserver' in window) {
    const vistos = new Set()
    const mirar = new IntersectionObserver((es) => {
      es.forEach((e) => (e.isIntersecting ? vistos.add(e.target) : vistos.delete(e.target)))
      const pasada = botonesPortada.getBoundingClientRect().bottom < 0
      barra.classList.toggle('visible', pasada && !vistos.has(botonesPortada) && !vistos.has(cierre))
    })
    mirar.observe(botonesPortada)
    mirar.observe(cierre)
  }

  // Selector de idioma: lleva a la misma sección en el otro idioma (las anclas se llaman igual en los dos).
  const secciones = [...d.querySelectorAll('main section[id]')]
  const seccionActual = () => {
    let id = ''
    for (const s of secciones) if (s.getBoundingClientRect().top <= innerHeight * 0.35) id = s.id
    return id === 'top' ? '' : id
  }
  d.querySelectorAll('a[data-idioma]').forEach((a) => {
    const base = a.getAttribute('href').split('#')[0]
    const actualizar = () => { const id = seccionActual(); a.href = base + (id ? '#' + id : '') }
    a.addEventListener('pointerdown', actualizar)
    a.addEventListener('focus', actualizar)
    a.addEventListener('click', actualizar)
  })
})()
</script>
</body>
</html>
'''


def selector_idioma(lang):
    """EN | ES. El idioma actual va marcado con aria-current; el otro es un enlace."""
    if lang == 'en':
        return ('<a href="./" aria-current="page" lang="en" hreflang="en" title="English">EN</a>'
                '<span aria-hidden="true">|</span>'
                '<a href="es/" data-idioma lang="es" hreflang="es" title="Español">ES</a>')
    return ('<a href="../" data-idioma lang="en" hreflang="en" title="English">EN</a>'
            '<span aria-hidden="true">|</span>'
            '<a href="./" aria-current="page" lang="es" hreflang="es" title="Español">ES</a>')


def pie_idioma(lang):
    if lang == 'en':
        return '<a href="es/" data-idioma lang="es" hreflang="es">Español</a>'
    return '<a href="../" data-idioma lang="en" hreflang="en">English</a>'


def valores(lang):
    R = '' if lang == 'en' else '../'
    v = {k: par[IDIOMAS.index(lang)] for k, par in TEXTOS.items()}
    v.update({
        'R': R,
        'canonical': DOMINIO + ('/' if lang == 'en' else '/es/'),
        'og_image': f'{DOMINIO}/assets/' + ('og-image.jpg' if lang == 'en' else 'og-image-es.jpg'),
        'og_locale_alt': 'es_CL' if lang == 'en' else 'en_US',
        'json_ld': json_ld(lang),
        'idioma': selector_idioma(lang),
        'pie_idioma': pie_idioma(lang),
        'wa_hola': wa(i(MENSAJES['hola'], lang)),
        'wa_demo': wa(i(MENSAJES['demo'], lang)),
        'wa_presencia': wa(i(MENSAJES['presencia'], lang)),
        'wa_mensual': wa(i(MENSAJES['mensual'], lang)),
        'ficha': ficha(lang),
        'monto_web': monto_web(lang),
        'monto_mensual': monto_mensual(lang),
        'boton_plan_web': boton_plan_web(lang),
        'barra_wa': barra_wa(lang),
        'franja': franja(),
        'obras': obras(lang, R),
        'pasos': pasos(lang),
        'servicios': servicios(lang),
        'preguntas': preguntas(lang),
    })
    # Los textos que van dentro de atributos (title, description) no llevan HTML
    for k in ('title', 'description'):
        v[k] = html.escape(v[k], quote=True)
    return v


def render(lang):
    v = valores(lang)
    faltan = set()

    def poner(m):
        clave = m.group(1)
        if clave not in v:
            faltan.add(clave)
            return m.group(0)
        return v[clave]

    salida = re.sub(r'\[\[(\w+)\]\]', poner, PLANTILLA)
    if faltan:
        raise SystemExit(f'Faltan textos en {lang}: {sorted(faltan)}')
    return salida


PAGINA_404 = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found · Página no encontrada · Warmwake</title>
<meta name="robots" content="noindex">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<style>
@font-face{font-family:"Fraunces";font-weight:300 800;font-display:swap;src:url(/assets/fonts/fraunces.woff2) format("woff2")}
@font-face{font-family:"DM Sans";font-weight:300 800;font-display:swap;src:url(/assets/fonts/dm-sans.woff2) format("woff2")}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100svh;display:grid;place-items:center;padding:32px 22px;background:#f7f1e6;color:#221a12;font:400 1.05rem/1.6 "DM Sans",system-ui,sans-serif;text-align:center}
main{max-width:34rem}
svg{width:92px;height:92px}
h1{margin:18px 0 0;font:500 clamp(2rem,6vw,2.8rem)/1.05 "Fraunces",Georgia,serif;letter-spacing:-.02em}
p{margin:12px 0 0;color:#65574a}
.es{margin-top:28px;padding-top:24px;border-top:1px solid rgba(34,26,18,.14)}
.es h2{margin:0;font:500 clamp(1.6rem,5vw,2.2rem)/1.1 "Fraunces",Georgia,serif}
a.boton{display:inline-flex;align-items:center;min-height:48px;margin-top:16px;padding:0 24px;border-radius:999px;background:#e3a23c;color:#23170a;font-weight:700;text-decoration:none}
a.boton:hover{background:#efb95f}
a:focus-visible{outline:2px solid #8f540d;outline-offset:3px}
</style>
</head>
<body>
<main>
  <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M8 20a8 8 0 0 1 16 0z" fill="#e3a23c"/><path d="M16 9V6M23.8 12.2l2.1-2.1M8.2 12.2l-2.1-2.1" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M3 20h26" stroke="#221a12" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M9 24.5h14M12.5 28.5h7" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/></svg>
  <h1>This page doesn’t exist.</h1>
  <p>The link may be old or mistyped.</p>
  <a class="boton" href="/">Go to Warmwake</a>
  <div class="es" lang="es">
    <h2>Esta página no existe.</h2>
    <p>Puede que el enlace esté viejo o mal escrito.</p>
    <a class="boton" href="/es/">Ir a Warmwake en español</a>
  </div>
</main>
</body>
</html>
'''

ROBOTS = f'''User-agent: *
Allow: /

Sitemap: {DOMINIO}/sitemap.xml
'''

SITEMAP = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{DOMINIO}/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="{DOMINIO}/"/>
    <xhtml:link rel="alternate" hreflang="es" href="{DOMINIO}/es/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMINIO}/"/>
  </url>
  <url>
    <loc>{DOMINIO}/es/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="{DOMINIO}/"/>
    <xhtml:link rel="alternate" hreflang="es" href="{DOMINIO}/es/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMINIO}/"/>
  </url>
</urlset>
'''


# ============================================================================
# Imágenes: favicons y og-image, dibujados en HTML y fotografiados con Chrome headless
# ============================================================================
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

ICONO_HTML = '''<!doctype html><html><head><style>html,body{margin:0;background:transparent}
div{width:180px;height:180px;border-radius:40px;background:#1b130d;display:grid;place-items:center}
svg{width:142px;height:142px;color:#f4ead9}</style></head><body><div>
<svg viewBox="0 0 32 32"><path d="M8 20a8 8 0 0 1 16 0z" fill="#e3a23c"/><path d="M16 9V6M23.8 12.2l2.1-2.1M8.2 12.2l-2.1-2.1" stroke="#e3a23c" stroke-width="2.2" stroke-linecap="round" fill="none"/><path d="M3 20h26" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" fill="none"/><path d="M9 24.5h14M12.5 28.5h7" stroke="#e3a23c" stroke-width="2.2" stroke-linecap="round" fill="none"/></svg>
</div></body></html>'''

ICONO_CHICO_HTML = '''<!doctype html><html><head><style>html,body{margin:0;background:transparent}
div{width:256px;height:256px;border-radius:52px;background:#1b130d;display:grid;place-items:center}
svg{width:236px;height:236px}</style></head><body><div>
<svg viewBox="0 0 32 32"><path d="M6 19a10 10 0 0 1 20 0z" fill="#e3a23c"/><path d="M3 19h26" stroke="#f4ead9" stroke-width="2.6" stroke-linecap="round" fill="none"/><path d="M9 24.5h14" stroke="#e3a23c" stroke-width="2.6" stroke-linecap="round" fill="none"/></svg>
</div></body></html>'''


def og_html(lang):
    if lang == 'en':
        h = 'Your business website, <em>built before you pay.</em>'
        sub = "See it live first. If you don't like it, you don't pay."
        pie = 'The international studio of SENTRY-CODE · warmwake.com'
    else:
        h = 'La página web de su negocio, <em>hecha antes de que pague.</em>'
        sub = 'La ve publicada primero. Si no le gusta, no paga.'
        pie = 'Estudio internacional de SENTRY-CODE · warmwake.com/es'
    tam = 60 if lang == 'en' else 54
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Fraunces";font-style:normal;font-weight:300 800;src:url(fonts/fraunces.woff2)}}
@font-face{{font-family:"Fraunces";font-style:italic;font-weight:300 800;src:url(fonts/fraunces-italic.woff2)}}
@font-face{{font-family:"DM Sans";font-weight:300 800;src:url(fonts/dm-sans.woff2)}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{position:relative;background:#f7f1e6;color:#221a12;font-family:"DM Sans",sans-serif}}
body::before{{content:"";position:absolute;right:-180px;bottom:-520px;width:1100px;height:1100px;border-radius:50%;background:radial-gradient(closest-side,rgba(227,162,60,.3),rgba(227,162,60,.08) 62%,rgba(227,162,60,0))}}
.marca{{position:absolute;left:72px;top:60px;display:flex;align-items:center;gap:12px;font:600 40px/1 "Fraunces",serif;letter-spacing:-.01em}}
.marca svg{{width:56px;height:56px;margin-top:-6px;color:#221a12}}
.col{{position:absolute;left:72px;top:150px;width:590px}}
h1{{margin:0;font:500 {tam}px/1.04 "Fraunces",serif;letter-spacing:-.02em}}
h1 em{{display:block;font-style:italic;font-weight:400;color:#8f540d}}
.col p{{margin:26px 0 0;width:560px;font-size:25px;line-height:1.4;color:#3d3126}}
.pie{{position:absolute;left:72px;bottom:56px;width:920px;margin:0;font-size:20px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#8f540d}}
.nav{{position:absolute;right:-40px;top:118px;width:560px;border-radius:14px;border:1px solid rgba(34,26,18,.3);background:#fffaf1;overflow:hidden;box-shadow:0 40px 60px -36px rgba(60,38,12,.6)}}
.barra{{display:flex;gap:7px;padding:11px 14px;border-bottom:1px solid rgba(34,26,18,.14)}}
.barra i{{width:11px;height:11px;border-radius:50%;background:#d9ccb8}}
.nav img{{display:block;width:100%}}
.cel{{position:absolute;right:28px;top:300px;width:136px;border-radius:20px;border:6px solid #221a12;box-shadow:0 30px 50px -20px rgba(60,38,12,.6)}}
</style></head><body>
<div class="marca"><svg viewBox="0 0 32 32"><path d="M8 20a8 8 0 0 1 16 0z" fill="#e3a23c"/><path d="M16 9V6M23.8 12.2l2.1-2.1M8.2 12.2l-2.1-2.1" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M3 20h26" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/><path d="M9 24.5h14M12.5 28.5h7" stroke="#e3a23c" stroke-width="2" stroke-linecap="round" fill="none"/></svg>Warmwake</div>
<div class="col"><h1>{h}</h1>
<p>{sub}</p></div>
<p class="pie">{pie}</p>
<div class="nav"><div class="barra"><i></i><i></i><i></i></div><img src="trabajos/carla-ashly-pc.webp"></div>
<img class="cel" src="trabajos/carla-ashly.jpg">
</body></html>'''


def foto_chrome(html_path, png_path, ancho, alto, transparente=False):
    args = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
            f'--window-size={ancho},{alto}', '--virtual-time-budget=4000', f'--screenshot={png_path}']
    if transparente:
        args.append('--default-background-color=00000000')
    args.append(Path(html_path).resolve().as_uri())
    subprocess.run(args, check=True, capture_output=True, timeout=120)


def imagenes():
    from PIL import Image
    assets = RAIZ / 'assets'
    tmp = RAIZ / '_tmp_imagenes'
    tmp.mkdir(exist_ok=True)
    try:
        # 180 px (apple-touch-icon) y 32 px desde el símbolo completo
        (tmp / 'icono.html').write_text(ICONO_HTML, encoding='utf-8')
        foto_chrome(tmp / 'icono.html', tmp / 'icono.png', 180, 180, transparente=True)
        grande = Image.open(tmp / 'icono.png').convert('RGBA').crop((0, 0, 180, 180))
        grande.save(assets / 'apple-touch-icon.png')
        grande.resize((32, 32), Image.LANCZOS).save(assets / 'favicon-32.png')
        # 16 px desde una versión simplificada (sol, horizonte y una estela) para que se lea
        (tmp / 'chico.html').write_text(ICONO_CHICO_HTML, encoding='utf-8')
        foto_chrome(tmp / 'chico.html', tmp / 'chico.png', 256, 256, transparente=True)
        chico = Image.open(tmp / 'chico.png').convert('RGBA').crop((0, 0, 256, 256))
        chico.resize((16, 16), Image.LANCZOS).save(assets / 'favicon-16.png')
        # og-image 1200 x 630, una por idioma (el HTML vive en assets/ para usar las fuentes y capturas)
        for lang, nombre in (('en', 'og-image.jpg'), ('es', 'og-image-es.jpg')):
            html_og = assets / f'_og-{lang}.html'
            html_og.write_text(og_html(lang), encoding='utf-8')
            try:
                foto_chrome(html_og, tmp / f'og-{lang}.png', 1200, 630)
            finally:
                html_og.unlink(missing_ok=True)
            Image.open(tmp / f'og-{lang}.png').convert('RGB').crop((0, 0, 1200, 630)).save(assets / nombre, quality=88, optimize=True, progressive=True)
    finally:
        for f in tmp.glob('*'):
            f.unlink()
        tmp.rmdir()
    print('imágenes listas: favicon-16/32, apple-touch-icon, og-image.jpg, og-image-es.jpg')


def _curvar(obj):
    """Apóstrofo tipográfico (’) en los textos en inglés; no toca enlaces."""
    if isinstance(obj, str):
        return obj if obj.startswith('http') else obj.replace("'", '’')
    if isinstance(obj, tuple):
        return tuple(_curvar(x) for x in obj)
    if isinstance(obj, list):
        return [_curvar(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _curvar(v) for k, v in obj.items()}
    return obj


def main():
    global TEXTOS, PASOS, OBRAS, SERVICIOS, PREGUNTAS
    TEXTOS, PASOS, OBRAS, SERVICIOS, PREGUNTAS = (_curvar(x) for x in (TEXTOS, PASOS, OBRAS, SERVICIOS, PREGUNTAS))
    (RAIZ / 'es').mkdir(exist_ok=True)
    (RAIZ / 'index.html').write_text(render('en'), encoding='utf-8', newline='\n')
    (RAIZ / 'es' / 'index.html').write_text(render('es'), encoding='utf-8', newline='\n')
    (RAIZ / '404.html').write_text(PAGINA_404, encoding='utf-8', newline='\n')
    (RAIZ / 'robots.txt').write_text(ROBOTS, encoding='utf-8', newline='\n')
    (RAIZ / 'sitemap.xml').write_text(SITEMAP, encoding='utf-8', newline='\n')
    (RAIZ / 'CNAME').write_text('warmwake.com\n', encoding='utf-8', newline='\n')
    print('listo: index.html, es/index.html, 404.html, robots.txt, sitemap.xml, CNAME')
    if '--imagenes' in sys.argv:
        imagenes()


if __name__ == '__main__':
    main()
