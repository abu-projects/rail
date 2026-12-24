"""Generate the bilingual static RAIL site. Run from any working directory."""
from pathlib import Path
from html import escape
from hashlib import sha256
import json
import struct
import os
from seo import META, metadata, discovery
from agent_ready import build as build_agent_resources

ROOT = Path(__file__).resolve().parents[1]
GALLERIES = json.loads((ROOT / 'assets/models/galleries.json').read_text())
IMAGE_SOURCES = json.loads((ROOT / 'assets/home/sources.json').read_text())
JS_VERSION = sha256((ROOT / "home.js").read_bytes()).hexdigest()[:12]
CSS_VERSION = sha256((ROOT / "home.css").read_bytes()).hexdigest()[:12]
# Embed a local Solar SVG so navigation arrows render identically on every host.
NAV_ARROW = (ROOT / "assets/icons/solar-arrow-right-up.svg").read_text().strip()
SOCIAL_ICONS = {name: (ROOT / f"assets/icons/{name}.svg").read_text().strip()
                for name in ("instagram", "facebook", "x", "tiktok")}

def directional_arrow(direction):
 return NAV_ARROW.replace('class="nav-arrow"', f'class="nav-arrow nav-arrow--{direction}"')
ROUTES = {
    'de': {'home':'index.html', 'models':'modelle.html', 'workshop':'werkstatt.html', 'about':'ueber-mich.html', 'contact':'kontakt.html', 'legal':'impressum.html', 'privacy':'datenschutz.html'},
    'en': {'home':'index.html', 'models':'models.html', 'workshop':'workshop.html', 'about':'about.html', 'contact':'contact.html', 'legal':'legal-notice.html', 'privacy':'privacy.html'},
}
for routes in ROUTES.values():
 routes['not_found'] = '404.html'
COPY = {
 'de': {
  'follow_me':'Folge mir auf:','home':'Startseite','models':'Modelle','workshop':'Werkstatt','about':'Über mich','contact':'Kontakt','legal':'Impressum','privacy':'Datenschutz',
  'skip':'Zum Inhalt springen','navigation':'Hauptnavigation','language':'Sprache wählen','menu':'Menü','close':'Schliessen','open_menu':'Menü öffnen','close_menu':'Menü schliessen','top':'Nach oben','country':'Schweiz','pages':'Entdecke RAIL','legal_nav':'Rechtliche Seiten',
  'intro':'Vier Modelle.<br>Eine Handschrift.','intro_text':'RAIL Cycles aus der Zentralschweiz. Entdecke die Fahrräder, wirf einen Blick in die Werkstatt und lerne Sam kennen.',
  'models_teaser':'Von Gravel bis Trail. Vier Fahrräder, jedes mit seinem eigenen Namen.','workshop_teaser':'Dort, wo aus einzelnen Teilen ein Fahrrad wird.','about_teaser':'Sam. Der Mensch hinter RAIL Cycles.',
  'all_models':'Alle Modelle entdecken','see_workshop':'Die Werkstatt entdecken','meet_samuel':'Sam kennenlernen','talk':'Lass uns über dein Bike sprechen.','contact_title':'Dein Weg zu RAIL.','get_contact':'Kontakt aufnehmen',
  'models_title':'Die RAIL Familie.','models_intro':'Vier Modelle. Von Gravel bis Trail. Entdecke die Fahrräder und sprich mit Sam über das Modell, das dich interessiert.',
  'model_question':'Du möchtest mehr über dieses Modell erfahren? Sam beantwortet deine Fragen persönlich.','enquire':'Modell anfragen','category':'Kategorie','model_nav':'Direkt zum Modell',
  'workshop_title':'Hier entsteht<br>dein RAIL.','workshop_intro':'Vom Rahmen an der Werkbank bis zum fertigen Fahrrad: ein Blick dorthin, wo RAIL entsteht.','bench':'An der Werkbank.','details':'Ein Blick auf die Details.','workshop_alt':'Sam arbeitet an einem Fahrradrahmen an der Werkbank','detail_alt':'Sam prüft einen eingespannten Fahrradrahmen',
  'about_title':'Der Mensch<br>hinter RAIL.','about_intro':'Ich bin Sam – der Mensch hinter RAIL Cycles. Du möchtest mehr über meine Fahrräder erfahren? Schreib mir.','portrait_alt':'Sam mit einem RAIL Fahrrad, Schwarz-Weiss-Porträt',
  'contact_intro':'Eine Frage zu einem Modell oder zu RAIL? Schreib Sam direkt.','email':'E-Mail','address':'Adresse','email_cta':'E-Mail schreiben','subject':'Anfrage: RAIL',
  'legal_title':'Impressum.','operator':'Kontakt und Website-Verantwortlicher','website':'Website','privacy_title':'Datenschutz.',
  'draft':'Entwurf · Angaben zum Hosting und zur Datenbearbeitung sind vor Veröffentlichung zu vervollständigen.',
  'privacy_sections':[
   ('Kontakt','Bei Fragen zum Datenschutz nutze bitte das Kontaktformular. RAIL Cycles kommt aus der Zentralschweiz.'),
   ('Kontakt per E-Mail','Wenn du das Formular absendest, werden dein Name, deine E-Mail-Adresse, das ausgewählte Modell und deine Nachricht über Cloudflare und Resend per E-Mail zur Bearbeitung deiner Anfrage übermittelt. Bitte sende keine sensiblen Daten. Die Website legt keine eigene Nachrichtendatenbank an. Resend bewahrt Nachrichteninhalte und Versandprotokolle für 30 Tage auf; eine Kopie bleibt im Postfach des Empfängers.'),
   ('Cookies und externe Inhalte','Diese Website-Version verwendet keine Analyse- oder Werbeskripte und setzt selbst keine Cookies. Die Sprachwahl erfolgt über Seitenlinks. Bilder und Schriftarten werden zusammen mit der Website bereitgestellt; Karten und Social-Media-Inhalte sind nicht eingebettet.'),
   ('Hosting','Die Website wird über Cloudflare Pages bereitgestellt. Cloudflare verarbeitet zur Auslieferung und Absicherung technische Verbindungsdaten wie IP-Adresse und Zeitpunkt des Zugriffs in seinem globalen Netzwerk. Für den E-Mail-Versand wird Resend mit der Versandregion Irland verwendet.'),
   ('Deine Anliegen','Für Auskunft, Berichtigung oder Löschung deiner personenbezogenen Daten kannst du dich an die oben genannte Kontaktadresse wenden. Die Bearbeitung richtet sich nach dem anwendbaren Datenschutzrecht.'),
  ],
 },
 'en': {
  'follow_me':'Follow me on:','home':'Home','models':'Models','workshop':'Workshop','about':'About me','contact':'Contact','legal':'Legal notice','privacy':'Privacy',
  'skip':'Skip to content','navigation':'Main navigation','language':'Choose language','menu':'Menu','close':'Close','open_menu':'Open menu','close_menu':'Close menu','top':'Back to top','country':'Switzerland','pages':'Discover RAIL','legal_nav':'Legal pages',
  'intro':'Four models.<br>One signature.','intro_text':'RAIL Cycles from Central Switzerland. Explore the bikes, step inside the workshop and meet Sam.',
  'models_teaser':'From gravel to trail. Four bikes, each with a name of its own.','workshop_teaser':'Where individual parts become a bicycle.','about_teaser':'Sam. The person behind RAIL Cycles.',
  'all_models':'Explore all models','see_workshop':'Explore the workshop','meet_samuel':'Meet Sam','talk':'Let’s talk about your bike.','contact_title':'Your way to RAIL.','get_contact':'Get in touch',
  'models_title':'The RAIL family.','models_intro':'Four models. From gravel to trail. Explore the bikes and talk to Sam about the model that interests you.',
  'model_question':'Want to know more about this model? Sam will answer your questions personally.','enquire':'Enquire about this model','category':'Category','model_nav':'Jump to a model',
  'workshop_title':'This is where<br>RAIL takes shape.','workshop_intro':'From a frame on the workbench to a finished bicycle: a glimpse into the place where RAIL takes shape.','bench':'At the workbench.','details':'A closer look at the details.','workshop_alt':'Sam working on a bicycle frame at the workbench','detail_alt':'Sam inspecting a bicycle frame held in a fixture',
  'about_title':'The person<br>behind RAIL.','about_intro':'I’m Sam, the person behind RAIL Cycles. Want to know more about my bicycles? Get in touch.','portrait_alt':'Black-and-white portrait of Sam with a RAIL bicycle',
  'contact_intro':'A question about a model or about RAIL? Write to Sam directly.','email':'Email','address':'Address','email_cta':'Write an email','subject':'Enquiry: RAIL',
  'legal_title':'Legal notice.','operator':'Contact and person responsible for this website','website':'Website','privacy_title':'Privacy.',
  'draft':'Draft · Hosting and data-processing details must be completed before publication.',
  'privacy_sections':[
   ('Contact','For privacy questions, please use the contact form. RAIL Cycles is based in Central Switzerland.'),
   ('Email enquiries','Submitting the form sends your name, email address, selected model and message by email through Cloudflare and Resend so your enquiry can be handled. Please do not send sensitive information. The website does not maintain its own message database. Resend retains message content and delivery logs for 30 days; a copy remains in the recipient’s mailbox.'),
   ('Cookies and external content','This website version uses no analytics or advertising scripts and does not itself set cookies. Language selection uses page links. Images and fonts are served with the website; maps and social-media content are not embedded.'),
   ('Hosting','This website is hosted on Cloudflare Pages. Cloudflare processes technical connection data, such as IP addresses and access times, across its global network to serve and protect the website. Email delivery uses Resend with the Ireland sending region.'),
   ('Your enquiries','You may use the contact details above to request access to, correction of or deletion of your personal data. Requests are handled under applicable data-protection law.'),
  ],
 }
}
COPY['de'].update({
 'featured':'Ausgewählte Modelle','view_model':'Modell ansehen','form_title':'Schreib Sam.','form_intro':'Erzähl uns, was du vorhast.','name':'Name','message':'Nachricht','optional':'optional','model_interest':'Welches Modell interessiert dich?','no_model':'Allgemeine Anfrage','send_message':'Nachricht senden','form_note':'Fülle die Pflichtfelder aus, um deine Anfrage zu senden.','required_note':'* Pflichtfeld','privacy_hint':'Informationen zur Bearbeitung deiner Anfrage:','no_js':'Bitte aktiviere JavaScript, um das Kontaktformular zu nutzen.'
})
COPY['en'].update({
 'featured':'Featured models','view_model':'View model','form_title':'Write to Sam.','form_intro':'Tell us what you have in mind.','name':'Name','message':'Message','optional':'optional','model_interest':'Which model interests you?','no_model':'General enquiry','send_message':'Send message','form_note':'Fill in the required fields to send your enquiry.','required_note':'* Required field','privacy_hint':'How your enquiry is handled:','no_js':'Please enable JavaScript to use the contact form.'
})

MODELS = [('truischjanid','Truischjanid','Enduro Hardtail'),('lopper','Lopper','Trail / Enduro'),('muetterschwandenberg','Muetterschwandeberg','Down Country / Trail'),('wichelsee','Wichelsee','Gravel')]

COPY['de'].update({
 'intro_text':'RAIL Cycles aus der Zentralschweiz. Von Gravel bis Enduro. Vier Modelle mit lokaler Verwurzelung.',
 'models_teaser':'Von Gravel bis Enduro. Vier Modelle mit lokaler Verwurzelung.',
 'models_intro':'Von Gravel bis Enduro. Vier Modelle mit lokaler Verwurzelung.',
 'about_teaser':'Ich bin Sam – der Mensch hinter RAIL Cycles.',
 'about_intro':'Das Velo ist meine älteste Liebesgeschichte. Diese Passion, verbunden mit technischer Ausbildung und einem grossen Interesse für handwerkliche Metallbearbeitung boten vor einigen Jahren den optimalen Nährboden das Abenteuer des selbst hergestellten Rahmens zu wagen. Umgeben von den passenden Freunden, allen voran Paddy, Steff, Flori, Sandro, Roman und Blizzy, geniesse ich den handwerklichen Ausgleich zum Beruf und das Privileg meine eigenen Produkte auf Touren und an Rennen zu fahren. Die Werkstatt mit den Handfeilen, den Lochsägen, den Lehren und dem hohen Argongehalt in der Luft lassen mich die Zeit vergessen und erlauben es mir den kleinen Details Beachtung zu schenken.',
 'meet_samuel':'Sam kennenlernen','form_title':'Schreib Sam.','contact_intro':'Die Bikes kommen aus der Zentralschweiz. Du möchtest mehr erfahren? Schreib mir.',
 'model_question':'Du möchtest mehr über dieses Modell erfahren? Schreib mir.',
 'no_js':'Bitte aktiviere JavaScript, um das Kontaktformular zu nutzen.',
 'family_copy':'Die Rail Familie wird aus 25CrMo4 von Hand WIG geschweisst. Die Rohre stammen von Reynolds und Columbus und wurden für die jeweiligen Belastungen sorgfältig ausgewählt. Die gefrästen Teile werden am Zürichsee hergestellt. Ausfallenden entsprechen dem UDH Standard. Alle Rahmen werden kathaphoretisch tauchlackiert und dann Pulverbeschichtet für ultimativen Schutz vor Korrosion und Abnützung. Das Tretlager wird mit Serienummer und Namen graviert, die Farbwahl steht dir frei.',
 'price_note':'Richtpreise gelten für den fertig beschichteten und gefrästen Rahmen.',
 'price_label':'Richtpreis','family_label':'Von Hand gefertigt.','action_title':'Draussen zu Hause.',
 'action_intro':'RAIL auf dem Trail.','location':'Zentralschweiz',
 'action_alt':'Mountainbiker auf einem Trail','photo_alt':'Detail aus der Rahmenfertigung',
})
COPY['en'].update({
 'intro_text':'RAIL Cycles from Central Switzerland. From gravel to enduro. Four models with local roots.',
 'models_teaser':'From gravel to enduro. Four models with local roots.',
 'models_intro':'From gravel to enduro. Four models with local roots.',
 'about_teaser':'I’m Sam – the person behind RAIL Cycles.',
 'about_intro':'Cycling is my longest-standing love affair. This passion, combined with my technical education and a keen interest in metalworking, provided the perfect breeding ground a few years ago to embark on the adventure of building my own first frame. Surrounded by the right friends – first and foremost Paddy, Steff, Flori, Sandro, Roman and Blizzy – I enjoy the craftsmanship that provides a balance to my day job and the privilege of riding my own creations on tours and in races. The workshop, with its hand files, hole saws, jigs and the high concentration of argon in the air, makes me lose track of time and allows me to pay close attention to the small details.',
 'meet_samuel':'Meet Sam','form_title':'Write to Sam.','contact_intro':'The bikes come from Central Switzerland. Want to know more? Write to me.',
 'model_question':'Want to know more about this model? Write to me.',
 'no_js':'Please enable JavaScript to use the contact form.',
 'family_copy':'The Rail family is TIG-welded by hand from 25CrMo4 Reynolds and Columbus tubing. The tubes are carefully selected for the locations and loads of each model. Machined parts are made in a town near lake Zurich. Dropouts follow the UDH standard. Every frame is cathodic dip-coated and then powder-coated for ultimate protection against corrosion and wear. The bottom bracket is engraved with serial number and your name. Give me your favourite RAL code of your choice for the powder coating.',
 'price_note':'ROM prices are for the finished, coated and machined frame.',
 'price_label':'ROM price','family_label':'Made by hand.','action_title':'At home outdoors.',
 'action_intro':'RAIL on the trail.','location':'Central Switzerland',
 'action_alt':'Mountain biker riding a trail','photo_alt':'Detail from frame fabrication',
})
SPECS = {
 'de': {
  'truischjanid':(['Lange Kettenstreben und super flacher Steuerwinkel, steiler Sitzwinkel','160–170 mm Federweg'],'Ein Hardtail für dein nächstes Endurorennen, <strong>truisch ja nid!</strong>'),
  'lopper':(['Das gewählte Designkonzept des abgestützten Eingelenkers besticht mit seiner Einfachheit und nutzt das 4130 Material optimal bei seinen Stärken.', 'Federweg hinten: 155 bis 160 mm Federweg (abhängig vom Dämpferhub und Kettenstrebenlänge).', 'Gross dimensionierte Rillenkugellager ermöglichen ein gutes Ansprechverhalten des Hinterbaus und eine lange Lebensdauer. Die Lager sind von Aussen sehr gut zugänglich und können optimal gepflegt werden. Sie sind im Hauptdrehpunkt in den Kettenstreben platziert, um die Distanz zwischen den Lagerpunkten zu maximieren und so das Hebelverhältnis bei Seitenlasten (Scandi Flick) zu optimieren.', 'Die Geometrie wird auf den Fahrer so angepasst, das eine ausgeglichene Schwerpunktlage in Bezug auf die Fahrgeometrie, als auch auf die Fahrwerkkinematik resultiert.', 'Die Längen des Hauptrahmens und der Kettenstreben, werden auf jeden Kunden angepasst, um eine perfekte Balance in Bezug auf Up- und Downhill zu erlangen.', 'Ein flacher Lenkwinkel nimmt Schläge an der Front besser auf und die Lenkgeometrie bleibt beim Anbremsen länger erhalten.', 'Federweg vorne: Gabeln mit 160 bis 170 mm'],'Ein Enduro -Trail Bike das auch gerne mal an einem Endurorennen mitmischt.'),
  'muetterschwandenberg':(['Basierend auf dem gleichen Fullsuspension- Konzept wie beim Lopper, gilt auch beim Muetterschwandeberg (MsB): Elegant Symplicity. Dabei werden die Materialeigenschaften von 4130 ideal ausgenutzt.', 'Durch den etwas geringeren Federweg und einem bewusst leicht höher gewählten Hauptdrehpunkt des Hinterbaus, fährt sich das MsB etwas straffer und spritziger, klettert mit offenem Dämpfer technische Trails hinauf und überrascht dabei mit viel Traktion.', 'Federweg hinten: 125 bis 130 mm Federweg (abhängig vom Dämpferhub und Kettenstrebenlänge).', 'Die Geometrie wird auf den Fahrer so angepasst, das eine ausgeglichene Schwerpunktlage in Bezug auf die Fahrgeometrie, als auch auf die Fahrwerkkinematik entsteht.', 'Längere Hauptrahmen und längere Kettenstreben, insbesondere bei grossen Personen, ergeben eine perfekte Balance in Bezug auf Up- und Downhill.', 'Ein tendenziell flacher Lenkwinkel nimmt Schläge an der Front besser auf und die Lenkgeometrie bleibt beim Anbremsen länger erhalten.', 'Federweg vorne: Gabeln mit 140 bis 150 mm'],'Ein Trail - DownCountry Bike - mit enorm breitem Einsatzbereich. Von verschlungenen Jura- Trails, über die zentralschweizer Pfade bis zu den Walliser Wegen, das MsB ist der ultimative Untersatz!'),
  'wichelsee':(['Geometriefreiheit fast ohne Limiten','Hardpoints nach freier Wahl'],'Klassisch, filigran, langlebig, ruhige Seele'),
 },
 'en': {
  'truischjanid':(['Long chainstays, a super slack head angle and a steep seat angle','160–170 mm travel'],'A hardtail for your next enduro race, <strong>you don’t dare - do you?</strong>'),
  'lopper':(['The chosen design concept of the supported single-pivot suspension impresses with its simplicity and makes optimum use of the 4130’s material properties.', 'Rear travel: 155 to 160 mm (depending on shock travel and chainstay length).', 'Large-diameter deep-groove ball bearings ensure good responsiveness of the rear triangle and a long service life. The bearings are easily accessible from the outside, allowing for optimal maintainability. The main pivot bearings are integrated into the chainstays to maximise the distance between the bearing points, thereby optimising the lever ratio under lateral loads (Scandi Flick).', 'The geometry is tailored to the rider in such a way as to result in a balanced centre of gravity in relation to both the riding geometry and the suspension kinematics.', 'The lengths of the main frame and the chainstays are tuned to the customer to achieve a perfect balance for both uphill and downhill riding.', 'A flat head angle better absorbs impacts at the front, and the steering geometry is maintained for longer when braking.', 'Front suspension travel: forks with 160 to 170 mm'],'An enduro trail bike that’s also happy to compete in the occasional enduro race.'),
  'muetterschwandenberg':(['Based on the same full-suspension concept as the Lopper, the Muetterschwandeberg (MsB) also embodies Elegant Symplicity. This makes ideal use of the material properties of 4130 steel.', 'Thanks to the shorter travel and a rear triangle pivot point deliberately set slightly higher, the MsB rides with a stiffer and more responsive feel; it climbs technical trails with the shock open, whilst surprising with plenty of traction.', 'Rear travel: 125 to 130 mm (depending on shock travel and chainstay length).', 'The geometry is tailored to the rider in such a way as to create a balanced centre of gravity in relation to both the riding geometry and the suspension kinematics.', 'Longer main frame and longer chainstays, particularly for taller riders, result in a perfect balance between uphill and downhill performance.', 'A flat head angle absorbs impacts at the front more effectively, and the steering geometry is maintained for longer when braking.', 'Front suspension travel: forks with 140 to 150 mm'],'A trail and down-country bike with an incredibly wide range of use. From the winding trails of the Jura, through the paths of Central Switzerland, to the trails of Valais, the MsB is the ultimate ride!'),
  'wichelsee':(['Almost unlimited geometry freedom','Hardpoints positioned to your choice'],'Classic, delicate, durable, a calm soul'),
 },
}
PRICES = {'truischjanid':'2’500','lopper':'3’100','muetterschwandenberg':'3’100','wichelsee':'2’500'}
if os.environ.get('RAIL_HOSTING') == 'all-inkl':
 for language, contact, hosting in [
  ('de', 'Dein Name, deine E-Mail-Adresse, das gewählte Modell und deine Nachricht werden per E-Mail an RAIL Cycles gesendet. Die Website führt keine eigene Nachrichtendatenbank. Eine Kopie bleibt im Postfach. Bitte sende keine sensiblen Daten.',
   'ALL-INKL.COM stellt diese Website und das E-Mail-Postfach bereit. Der Server verarbeitet technische Verbindungsdaten wie IP-Adresse und Zugriffszeit zur Auslieferung und Absicherung der Website.'),
  ('en', 'Your name, email address, selected model and message are emailed to RAIL Cycles. The website does not keep a message database. A copy remains in the mailbox. Please do not send sensitive information.',
   'ALL-INKL.COM hosts this website and mailbox. The server processes connection data such as IP addresses and access times to deliver and protect the website.'),
 ]:
  sections = COPY[language]['privacy_sections']
  for index, (title, _) in enumerate(sections):
   if title in ('Kontakt per E-Mail', 'Email enquiries', 'Hosting'):
    sections[index] = (title, hosting if title == 'Hosting' else contact)

for lang in COPY:
 COPY[lang]['privacy_sections'][0] = ('Kontakt' if lang=='de' else 'Contact', 'Bei Fragen zum Datenschutz nutze bitte das Kontaktformular. RAIL Cycles kommt aus der Zentralschweiz.' if lang=='de' else 'For privacy questions, please use the contact form. RAIL Cycles is based in Central Switzerland.')
 COPY[lang]['privacy_sections'][-1] = ('Deine Anliegen' if lang=='de' else 'Your requests', 'Für Auskunft, Berichtigung oder Löschung deiner personenbezogenen Daten kannst du dich über das Kontaktformular melden.' if lang=='de' else 'For access, correction or deletion of your personal data, please get in touch using the contact form.')


def make_site(lang):
 c = COPY[lang]
 prefix = '../' if lang == 'en' else ''
 out = ROOT / 'en' if lang == 'en' else ROOT
 out.mkdir(exist_ok=True)
 def asset(path): return ('/' if page == 'not_found' else prefix) + path
 def route(key): return (('/en/' if lang == 'en' else '/') if page == 'not_found' else '') + ROUTES[lang][key]
 def image(name, alt, cls='', eager=False, sizes='(max-width: 767px) calc(100vw - 40px), 50vw'):
  widths = [800,1200,1600] if name == 'workshop' else [480,800] if name == 'workshop-detail' else [480,800,1200]
  w = 1200 if name == 'workshop' else 800
  original_width, original_height = IMAGE_SOURCES[name]['size']
  dims = f'width="{original_width}" height="{original_height}"'
  srcset = ', '.join(f'{asset(f"assets/home/{name}-{n}.webp")} {n}w' for n in widths)
  priority = ' fetchpriority="high"' if eager else ''
  avif = ', '.join(f'{asset(f"assets/home/{name}-{n}.avif")} {n}w' for n in widths)
  return f'<picture><source type="image/avif" srcset="{avif}" sizes="{sizes}"><img class="{cls}" src="{asset(f"assets/home/{name}-{w}.webp")}" srcset="{srcset}" sizes="{sizes}" {dims} loading="{"eager" if eager else "lazy"}" decoding="async"{priority} alt="{escape(alt)}"></picture>'
 def link(label, href, cls='text-link'):
  return f'<a class="{cls}" href="{href}">{label} {NAV_ARROW}</a>'
 def contact_strip():
  return f'<section class="contact"><div class="contact-inner wrap"><div><p class="eyebrow">{c["talk"]}</p><h2>{c["contact_title"]}</h2></div>{link(c["get_contact"],route("contact"),"button button-outline")}</div></section>'
 def heading(label, title, intro=''):
  return f'<div class="page-heading wrap"><p class="eyebrow">{label}</p><h1>{title}</h1>{f"<p class=page-intro>{intro}</p>" if intro else ""}</div>'

 for page, filename in ROUTES[lang].items():
  nav = ''.join(f'<a href="{route(k)}" {"aria-current=page" if page==k else ""}>{c[k]}</a>' for k in ['home','models','workshop','about','contact'])
  alternate = '../'+ROUTES['de'][page] if lang=='en' else 'en/'+ROUTES['en'][page]
  if page == 'not_found':
   alternate = '/404.html' if lang == 'en' else '/en/404.html'
  de_link = route(page) if lang=='de' else alternate
  en_link = route(page) if lang=='en' else alternate
  languages = f'<nav class="language-bar" aria-label="{c["language"]}"><a href="{de_link}" lang="de" hreflang="de-CH" {"aria-current=page" if lang=="de" else ""} aria-label="Deutsch">DE</a><span aria-hidden="true">/</span><a href="{en_link}" lang="en" hreflang="en" {"aria-current=page" if lang=="en" else ""} aria-label="English">EN</a></nav>'
  brand = f'<a class="brand" href="{route("home")}" aria-label="RAIL Cycles – {c["home"]}"><img src="{asset("assets/rail-transparent.svg")}" width="188" height="50" alt="RAIL"></a>'
  header = f'<header class="site-header" id="start"><div class="header-inner wrap">{brand}<nav class="main-nav" id="hauptnavigation" aria-label="{c["navigation"]}">{nav}</nav>{languages}<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="hauptnavigation" aria-label="{c["open_menu"]}" hidden><span>{c["menu"]}</span><span class="menu-icon" aria-hidden="true"></span></button></div></header>'
  social='<div class="social-links">'+''.join(f'<a class="social-item" href="{asset(f"assets/feedback/social-{i}.webp")}" data-photo data-photo-title="{name}" aria-label="{name}" title="{name}">{SOCIAL_ICONS[name.lower()]}</a>' for i,name in enumerate(['Instagram','Facebook','X','TikTok'],1))+'</div>'
  footer = f'<footer class="site-footer"><div class="footer-main wrap"><div class="footer-brand">{brand}</div><nav class="footer-nav" aria-label="{c["navigation"]}">{nav}</nav><div class="footer-social">{social}</div></div><div class="footer-bottom wrap"><span>© 2026 RAIL Cycles</span><nav class="legal-nav" aria-label="{c["legal_nav"]}"><a href="{route("legal")}">{c["legal"]}</a><a href="{route("privacy")}">{c["privacy"]}</a></nav><div class="footer-actions"><a href="#start" data-back-top>{c["top"]} {directional_arrow('up')}</a></div></div></footer><dialog class="photo-dialog" aria-labelledby="photo-title"><div class="photo-dialog-heading"><h2 id="photo-title"></h2><button type="button" data-close-photo aria-label="{c["close"]}"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button></div><img data-dialog-photo alt="{c["photo_alt"]}"></dialog>'


  if page == 'home':
   hero = (ROOT/'scripts/templates/home-hero.html').read_text().replace('{{NAV_ARROW}}', NAV_ARROW).replace('{{ARROW_LEFT}}', directional_arrow('left')).replace('{{ARROW_RIGHT}}', directional_arrow('right')).replace('href="#modelle"',f'href="{route("models")}"')
   hero = hero.replace('class="scroll-link" href="'+route('models')+'"','class="scroll-link" href="#entdecken"')
   if lang=='en':
    for a,b in {'RAIL CYCLES - ZENTRALSCHWEIZ':'RAIL CYCLES - CENTRAL SWITZERLAND','Modelle entdecken':'Explore the models','Entdecke RAIL':'Discover RAIL','Diashow':'Slideshow','Bild 1 von 3':'Image 1 of 3','Vorheriges Bild':'Previous image','Nächstes Bild':'Next image','Slideshow pausieren':'Pause slideshow','Vier RAIL Fahrräder vor einer alten Verladerampe':'Four RAIL bicycles in front of an old loading platform','Die RAIL Modelle gemeinsam vor der Verladerampe':'The RAIL models together at the loading platform','Das weisse RAIL Lopper vor einem Industriegebäude':'The white RAIL Lopper in front of an industrial building'}.items(): hero=hero.replace(a,b)
    hero=hero.replace('assets/', '../assets/')
   cards=[]
   card_sizes='(max-width: 767px) calc(100vw - 40px), (max-width: 1023px) calc((100vw - 88px) / 2), (max-width: 1456px) calc((100vw - 168px) / 4), 322px'
   for slug,name,category in MODELS:
    cards.append(f'<article class="featured-model"><a class="featured-photo featured-photo--{slug}" href="{route("models")}#{slug}" aria-label="{c["view_model"]}: {name}">{image(slug,"RAIL "+name,sizes=card_sizes)}</a><p class="eyebrow">{category}</p><h3>{name}</h3>{link(c["view_model"],route("models")+"#"+slug)}</article>')
   content=hero+f'<section class="home-featured section wrap" id="entdecken"><div class="section-heading"><div><p class="eyebrow">{c["featured"]}</p><h2>{c["intro"]}</h2></div><p class="section-intro">{c["models_teaser"]}</p></div><div class="featured-grid">{"".join(cards)}</div><div class="section-view">{link(c["all_models"],route("models"),"button button-outline")}</div></section>'
   action_photos=''.join(f'<figure><img src="{asset(f"assets/feedback/action-{i}-1200.webp")}" srcset="{asset(f"assets/feedback/action-{i}-480.webp")} 480w, {asset(f"assets/feedback/action-{i}-800.webp")} 800w, {asset(f"assets/feedback/action-{i}-1200.webp")} 1200w" sizes="{"100vw" if i == 2 else "(max-width:767px) calc(100vw - 40px), 50vw"}" loading="lazy" alt="{c["action_alt"]}" width="1200" height="800"></figure>' for i in [2,5,11])
   content+=f'<section class="home-action section wrap"><div class="section-heading"><div><p class="eyebrow">{c["action_intro"]}</p><h2>{c["action_title"]}</h2></div></div><div class="action-grid">{action_photos}</div></section>'
   content+=f'<section class="home-workshop section"><div class="home-story wrap"><figure>{image("workshop",c["workshop_alt"])}</figure><div class="home-story-copy"><p class="eyebrow">{c["workshop"]}</p><h2>{c["workshop_title"]}</h2><p>{c["workshop_intro"]}</p>{link(c["see_workshop"],route("workshop"),"button button-outline")}</div></div></section>'
   content+=f'<section class="home-story home-about section wrap"><div class="home-story-copy"><p class="eyebrow">{c["about"]}</p><h2>{c["about_title"]}</h2><p>{c["about_teaser"]}</p>{link(c["meet_samuel"],route("about"),"button button-outline")}</div><figure>{image("samuel",c["portrait_alt"])}</figure></section>'+contact_strip()
  elif page=='models':
   jumps=''.join(f'<a href="#{slug}">{name}</a>' for slug,name,_ in MODELS)
   content=heading(c['models'],c['models_title'],c['models_intro'])+f'<section class="family-intro wrap"><p class="eyebrow">{c["family_label"]}</p><p>{c["family_copy"]}</p><p class="price-note">{c["price_note"]}</p></section><nav class="model-jumps wrap" aria-label="{c["model_nav"]}">{jumps}</nav><div class="model-details wrap">'
   for n,(slug,name,category) in enumerate(MODELS,1):
    alt=f'RAIL {name} – '+('vollständige Seitenansicht' if lang=='de' else 'complete side view')
    specs,description=SPECS[lang][slug]
    price_note = c['price_note']
    if lang == 'de' and slug in ('lopper', 'muetterschwandenberg'):
     price_note = price_note.replace('Rahmen.', 'Rahmen ohne Federbein.')
    elif lang == 'en' and slug == 'muetterschwandenberg':
     price_note = price_note.replace('frame.', 'frame, excluding rear shock.')
    if slug in ('lopper', 'muetterschwandenberg'):
     model_copy = ''.join(f'<p class="model-description">{escape(paragraph)}</p>' for paragraph in [*specs, description])
    else:
     model_copy = ('<p class="model-warning">Warning: Long Vehicle</p>' if slug=='truischjanid' else '')+'<ul class="model-specs">'+''.join(f'<li>{escape(spec)}</li>' for spec in specs)+'</ul>'+f'<p class="model-description">{description}</p>'
    details = model_copy + f'<p class="model-price">{c["price_label"]}: CHF {PRICES[slug]}</p><p class="price-note">{price_note}</p>'
    wordmark_width, wordmark_height = struct.unpack('>II', (ROOT / f'assets/home/{slug}-wordmark.png').read_bytes()[16:24])
    content+=f'<section class="model-detail" id="{slug}" aria-labelledby="title-{slug}"><div class="model-detail-photo model-gallery" data-gallery="{escape(json.dumps([{**photo, 'src': asset(photo['src']), 'alt': photo[lang]} for photo in GALLERIES[slug]]), quote=True)}" role="region" aria-label="{escape(name)} {'Bildergalerie' if lang=='de' else 'photo gallery'}"><div class="model-gallery-frame">{image(slug,alt,eager=n==1)}</div><div class="model-gallery-controls" hidden><button type="button" data-gallery-prev aria-label="{'Vorheriges Bild' if lang=='de' else 'Previous image'}">←</button><span data-gallery-count></span><button type="button" data-gallery-next aria-label="{'Nächstes Bild' if lang=='de' else 'Next image'}">→</button><button type="button" data-gallery-play></button></div><p class="model-gallery-caption" data-gallery-caption>{alt}</p></div><div class="model-detail-copy"><p class="eyebrow">0{n} / {category}</p><h2 id="title-{slug}">{name}</h2><img class="model-wordmark" src="{asset(f"assets/home/{slug}-wordmark.png")}" width="{wordmark_width}" height="{wordmark_height}" alt="" loading="lazy" decoding="async">{details}{link(c["enquire"],route("contact")+"?model="+slug,"button button-outline")}</div></section>'
   content+='</div>'+contact_strip()
  elif page=='workshop':
   workshop_photos = [
    (44, 'Einblick in die RAIL Werkstatt', 'Inside the RAIL workshop', 4898, 3265),
    (36, 'WIG schweissen am Tretlager', 'TIG welding at the bottom bracket', 4898, 3265),
    (13, 'Die Rohrsattlungen werden von Hand zur Perfektion gefeilt', 'Tube mitering to perfection by hand file', 3265, 4898),
    (76, 'Sam mit Schweisshelm bei der Rahmenfertigung', 'Sam with a welding helmet during frame fabrication', 3265, 4898),
   ]
   gallery = '<div class="workshop-gallery">'
   for number,de_alt,en_alt,w,h in workshop_photos:
    alt = de_alt if lang == 'de' else en_alt
    caption = '' if number == 76 else alt
    source = asset(f'assets/workshop/workshop-{number}-1200.webp')
    full = asset(f'assets/workshop/workshop-{number}-1600.webp')
    srcset = ', '.join(f'{asset(f"assets/workshop/workshop-{number}-{width}.webp")} {width}w' for width in (480,800,1200,1600))
    figcaption = f'<figcaption>{escape(caption)}</figcaption>' if caption else ''
    gallery += f'<figure><a href="{full}" data-photo data-photo-title="{escape(caption)}"><img src="{source}" srcset="{srcset}" sizes="(max-width: 767px) calc(100vw - 40px), 50vw" width="{w}" height="{h}" loading="lazy" alt="{escape(alt)}"></a>{figcaption}</figure>'
   gallery += '</div>'
   content=heading(c['workshop'],c['workshop_title'],c['workshop_intro'])+f'<div class="workshop-page wrap"><figure class="workshop-establishing">{image("workshop",c["workshop_alt"],eager=True)}<figcaption>{c["bench"]}</figcaption></figure><figure class="workshop-closeup">{image("workshop-detail",c["detail_alt"])}<figcaption>{c["details"]}</figcaption></figure>{gallery}</div>'+contact_strip()
  elif page=='about':
   content=f'<section class="about-page wrap"><div class="about-copy"><p class="eyebrow">{c["about"]}</p><h1>{c["about_title"]}</h1><h2>Sam</h2><p>{c["about_intro"]}</p>{link(c["get_contact"],route("contact"),"button button-outline")}</div><figure>{image("samuel",c["portrait_alt"],eager=True)}<figcaption>Sam · RAIL Cycles</figcaption></figure></section>'
  elif page=='contact':
   options=''.join(f'<option value="{slug}">{name}</option>' for slug,name,_ in MODELS)
   form=f'''<section class="contact-form-section wrap" aria-labelledby="form-title"><div class="form-heading"><p class="eyebrow">{c['contact']}</p><h2 id="form-title">{c['form_title']}</h2><p>{c['form_intro']}</p><p class="form-delivery-note">{c['form_note']}</p></div><form class="contact-form" data-contact-form><div class="form-trap" aria-hidden="true"><label for="contact-website">Website</label><input id="contact-website" name="website" tabindex="-1" autocomplete="off"></div><p class="required-note">{c['required_note']}</p><div class="form-row"><div class="form-field"><label for="contact-name">{c['name']} *</label><input id="contact-name" name="name" autocomplete="name" required maxlength="100"></div><div class="form-field"><label for="contact-email">{c['email']} *</label><input id="contact-email" name="email" type="email" autocomplete="email" required maxlength="254"></div></div><div class="form-field"><label for="contact-model">{c['model_interest']} <span>({c['optional']})</span></label><select id="contact-model" name="model"><option value="">{c['no_model']}</option>{options}</select></div><div class="form-field"><label for="contact-message">{c['message']} *</label><textarea id="contact-message" name="message" rows="6" required maxlength="3000"></textarea></div><p class="form-privacy">{c['privacy_hint']} <a href="{route('privacy')}">{c['privacy']}</a>.</p><button class="button button-light" type="submit" disabled>{c['send_message']} {NAV_ARROW}</button><p class="form-status" data-form-status role="alert" hidden></p><noscript><p>{c['no_js']}</p></noscript></form></section>'''
   content=heading(c['contact'],c['contact_title'],c['contact_intro'])+'<p class="selected-model wrap" hidden></p>'+form+'<figure class="contact-photo wrap">'+image('workshop',c['workshop_alt'])+'</figure>'

  elif page=='not_found':
   missing_title = 'Seite nicht gefunden.' if lang == 'de' else 'Page not found.'
   missing_intro = ('Dieser Weg führt ins Leere. Die Seite wurde verschoben oder existiert nicht mehr. Entdecke RAIL von der Startseite aus.' if lang == 'de' else 'This route leads nowhere. The page has moved or no longer exists. Discover RAIL from the home page.')
   home_label = 'Zur Startseite' if lang == 'de' else 'Back to home'
   content = f'<section class="not-found wrap"><p class="eyebrow">RAIL Cycles / 404</p><p class="not-found-code" aria-hidden="true">404</p><h1>{missing_title}</h1><p class="page-intro">{missing_intro}</p><div class="not-found-actions">{link(home_label,route("home"),"button button-light")}{link(c["models"],route("models"),"button button-outline")}</div></section>'
  elif page=='legal':
   photo_rights_title = 'Urheberrecht an Fotografien' if lang == 'de' else 'Photograph copyright'
   photo_rights = ('Alle Fotografien auf dieser Website sind urheberrechtlich geschützt. Die Rechte verbleiben bei den jeweiligen Rechteinhabern. Jede Vervielfältigung, Veröffentlichung, Bearbeitung oder sonstige Nutzung bedarf der vorherigen Zustimmung der jeweiligen Rechteinhaber.' if lang == 'de' else 'All photographs on this website are protected by copyright. Rights remain with their respective holders. Reproduction, publication, modification or any other use requires prior permission from the respective rights holders.')
   content=heading(c['legal_nav'],c['legal_title'])+f'<article class="legal-copy wrap"><h2>{c["operator"]}</h2><address>RAIL Cycles<br>Sam<br>{c["location"]}</address><p><a href="{route("contact")}">{c["get_contact"]}</a></p><h2>{c["website"]}</h2><p>railcycles.ch</p><h2>{photo_rights_title}</h2><p>{photo_rights}</p>{link(c["privacy"],route("privacy"))}</article>'
  else:
   content=heading(c['legal_nav'],c['privacy_title'])+f'<article class="legal-copy wrap"><p class="draft-note">{c["draft"]}</p>'+''.join(f'<section><h2>{title}</h2><p>{text}</p></section>' for title,text in c['privacy_sections'])+'</article>'

  title='RAIL Cycles — HAND GMACHT' if page=='home' else (missing_title if page=='not_found' else c[page])+' — RAIL Cycles'
  description=escape(c.get(page+'_intro',c['intro_text']))
  if page != 'not_found':
   title, description = META[lang][page]
   description = escape(description, quote=True)
  seo = metadata(ROUTES, lang, page, MODELS, SPECS)
  if page == 'home':
   for media, name, widths in [('(max-width: 767px)', 'hero-mobile', [480,800]), ('(min-width: 768px)', 'hero-lineup', [800,1200,1600,2000])]:
    candidates = ', '.join(f'{asset(f"assets/home/{name}-{width}.avif")} {width}w' for width in widths)
    seo += f'<link rel="preload" as="image" type="image/avif" media="{media}" imagesrcset="{candidates}" imagesizes="100vw" fetchpriority="high">'

  html=f'''<!doctype html>
<html lang="{'de-CH' if lang=='de' else 'en'}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{description}"><meta name="theme-color" content="#0b0b0b"><title>{title}</title>
{seo}
<link rel="icon" href="{asset('rail.svg')}" type="image/svg+xml"><link rel="preload" href="{asset('assets/fonts/fjalla-one.woff2')}" as="font" type="font/woff2" crossorigin><link rel="preload" href="{asset('assets/fonts/barlow-regular.woff2')}" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{asset('home.css')}?v={CSS_VERSION}"><script src="{asset('home.js')}?v={JS_VERSION}" defer></script></head>
<body class="page-{page}"><a class="skip-link" href="#inhalt">{c['skip']}</a>{header}<main id="inhalt">{content}</main>{footer}</body></html>'''
  if page == 'not_found':
   html = html.replace('<head>', '<head><meta name="robots" content="noindex">')
  (out/filename).write_text(html)

for language in ROUTES:
 make_site(language)
discovery(ROOT, ROUTES)
build_agent_resources(ROOT, ROUTES, MODELS, SPECS, PRICES, COPY)
# Cloudflare serves the root fallback for missing URLs in either language.
# Keep complete localized markup so navigation and accessibility labels agree.
english_404 = (ROOT / 'en/404.html').read_text()
english_body = english_404.split('<body class="page-not_found">', 1)[1].split('</body>', 1)[0]
fallback = ROOT / '404.html'
selector = (ROOT / 'scripts/templates/not-found-language.js').read_text()
fallback.write_text(fallback.read_text().replace('</body>', f'<template id="not-found-english">{english_body}</template><script>{selector}</script></body>'))
print('Generated 16 pages: 5 main pages + 2 legal pages + 404 in German and English.')
