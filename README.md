# 🥭 MangoFlow

**Le framework SPA full-stack construit sur Django.**

MangoFlow transforme Django en une plateforme d'applications web modernes complète — routage par fichiers, réactivité côté client, server actions, temps réel — sans React, sans Vue, sans build JavaScript obligatoire. Pensez-le comme *le Next.js de l'écosystème Python/Django*.

![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![Django](https://img.shields.io/badge/django-5.2-092E20)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-pre--alpha-orange)
![Tests](https://img.shields.io/badge/tests-650%20passing-brightgreen)

```bash
pip install mangoflow
mango create myapp
cd myapp
mango dev
```

Votre application tourne en 30 secondes. Aucun `settings.py`, aucun `urls.py`, aucun `webpack.config.js`.

---

## Table des matières

- [Philosophie](#philosophie)
- [Tour d'horizon](#tour-dhorizon)
- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [Structure d'un projet](#structure-dun-projet)
- [Concepts clés](#concepts-clés)
  - [Configuration : `app.config.py`](#configuration--appconfigpy)
  - [Routage par fichiers](#routage-par-fichiers)
  - [Récupération de données déclarative : `{% query %}`](#récupération-de-données-déclarative--query-)
  - [Composants](#composants)
  - [Réactivité côté client : directives `x-*`](#réactivité-côté-client--directives-x-)
  - [Server Actions](#server-actions)
  - [Stores (état global)](#stores-état-global)
  - [Guards et middleware de route](#guards-et-middleware-de-route)
- [Fonctionnalités intégrées](#fonctionnalités-intégrées)
- [Référence CLI](#référence-cli)
- [Tests](#tests)
- [Déploiement](#déploiement)
- [Architecture interne](#architecture-interne)
- [Interopérabilité Django](#interopérabilité-django)
- [État du projet](#état-du-projet)
- [Licence](#licence)

---

## Philosophie

MangoFlow repose sur sept principes fondateurs :

1. **Django First** — MangoFlow *est* du Django. L'ORM, les migrations, l'admin, les signaux : tout l'écosystème reste accessible. Une commande `mango eject` permet même de revenir à un projet Django vanilla.
2. **Convention over Configuration** — un projet fonctionnel en 30 secondes ; les conventions de dossiers remplacent la configuration.
3. **Zero JavaScript Files** — la réactivité s'écrit en micro-expressions `x-*` directement dans le HTML. Du JS custom reste possible, mais n'est jamais requis.
4. **Performance by Default** — optimisation automatique des requêtes (`select_related`/`prefetch_related` injectés par analyse statique), détection N+1 en dev, SSG/ISR, prefetch au survol.
5. **Progressive Enhancement** — le cœur fonctionne sans JavaScript : SSR, navigation MPA, formulaires HTML standards. Le runtime client n'est qu'une amélioration.
6. **Batteries Included** — auth (sessions, JWT, MFA/TOTP, OAuth), i18n, cache, temps réel, PWA, SEO, feature flags, notifications… inclus et intégrés.
7. **Type-Safe** — validation des actions par annotations de types Python, tag `{% route %}` qui échoue à la compilation si la route n'existe pas, génération de déclarations TypeScript.

## Tour d'horizon

| Besoin | Solution MangoFlow |
|---|---|
| Routage | Par fichiers : `pages/blog/[slug].html` → `/blog/<slug>` |
| Données | `{% query "posts" from="blog.Post" filter="published=True" %}` compilé en ORM optimisé |
| Interactivité | Directives `x-data`, `x-model`, `@click`… (runtime ~ inspiré d'Alpine.js, morphing DOM via idiomorph) |
| Mutations | Server actions `@action` appelées par `x-action="blog.create_post"` |
| État global | Stores `@store` définis en Python, synchronisés côté client |
| Navigation SPA | Interception des liens, fetch de fragments, View Transitions API |
| Temps réel | Server-Sent Events (`{% live_query %}`, présence) — sans Django Channels |
| Auth | User email-first, guards `require_auth`/`require_role`, JWT, TOTP, OAuth Google/GitHub/OIDC — en pur Python |
| Rendu statique | `{# @static revalidate=3600 #}` (SSG + ISR) |
| Streaming LLM | `@action(stream=True)` + streaming token par token via SSE |

## Installation

**Prérequis :** Python ≥ 3.12. C'est tout — le runtime JavaScript est livré pré-compilé dans le package, aucune toolchain Node n'est nécessaire.

```bash
pip install mangoflow
```

Dépendances d'exécution (volontairement minimales) : `django>=5.2,<6.0`, `typer`, `rich`, `python-dotenv`.

Dépendances optionnelles activées si présentes : `Pillow` (pipeline d'images), `openpyxl` (export XLSX), `coverage` (couverture de tests), `watchdog` (HMR), `IPython` (shell), `django-debug-toolbar` (auto-configurée en dev).

## Démarrage rapide

```bash
mango create blog        # scaffolding interactif (base de données, CSS, etc.)
cd blog
mango dev                # serveur de développement sur http://127.0.0.1:8000
```

Créez `pages/blog/[slug].html` :

```html
{% query "article" from="blog.Article" get="slug=url.slug" %}

<article>
  <h1>{{ article.title }}</h1>
  {{ article.content }}
</article>

<div x-data="{ likes: {{ article.likes }} }">
  <button @click="likes++" x-action="blog.like_article" x-params="{id: {{ article.id }}}">
    ❤️ <span x-text="likes"></span>
  </button>
</div>
```

Puis `actions/blog.py` :

```python
from mangoflow import action

@action(auth_required=True, rate_limit="10/m")
def like_article(request, id: int):
    article = Article.objects.get(pk=id)
    article.likes += 1
    article.save()
    return {"likes": article.likes}
```

La route `/blog/<slug>` existe, la requête ORM est compilée et optimisée, l'action est exposée sur `/_mango/action/blog.like_article` avec validation des types, CSRF, rate-limiting et authentification. Aucun fichier de configuration touché.

## Structure d'un projet

`mango create` génère cette arborescence conventionnelle (chaque dossier est auto-découvert) :

```
myapp/
├── app.config.py          # Configuration unique et typée du projet
├── pages/                 # Routage par fichiers (.html = pages, .py = routes API)
│   ├── __layout.html      #   Layout racine (cascade sur les sous-dossiers)
│   ├── index.html         #   → /
│   └── blog/
├── components/            # Composants réutilisables (auto-découverts)
│   ├── ui/                #   Composants génériques (boutons, cartes…)
│   └── app/               #   Composants métier
├── models/                # Modèles Django (auto-découverts)
├── actions/               # Server actions @action (auto-découvertes)
├── stores/                # Stores d'état @store (auto-découverts)
├── middleware/            # Middleware custom du projet
├── signals/               # Handlers de signaux Django
├── validators/            # Validateurs custom
├── fixtures/              # Données initiales pour `mango db seed`
├── static/                # css/ js/ images/
├── templates/emails/      # Templates transverses (emails…)
├── tests/                 # Suite de tests (+ tests/e2e/)
├── migrations/            # Migrations Django
└── .mango/                # Répertoire de travail du framework (gitignoré)
```

**Fichiers spéciaux** (par dossier de `pages/`, en cascade racine → feuille) :

| Fichier | Rôle |
|---|---|
| `__layout.html` | Layout englobant — le contenu de la page s'insère via `{% page %}` |
| `__error.html` | Page d'erreur (reçoit `error.status`, `error.message`) |
| `__loading.html` | État de chargement |
| `__guard.py` | Contrôle d'accès avant la vue |
| `__middleware.py` | Middleware de route (enveloppe la vue) |

## Concepts clés

### Configuration : `app.config.py`

Un seul fichier de configuration, typé par dataclasses — il remplace `settings.py`, `urls.py`, `wsgi.py` et `manage.py` :

```python
from mangoflow import Config

config = Config(
    name="myapp",
    debug=True,
    secret_key="auto",                     # générée et stockée dans .mango/

    database=Config.Database(engine="sqlite"),
    build=Config.Build(css="vanilla", prefetch="viewport"),
    i18n=Config.I18n(default_language="fr", timezone="Europe/Paris"),
    security=Config.Security(allowed_hosts=["*"]),

    django_settings={},                    # échappatoire : settings Django bruts
    extra_urlpatterns=[],                  # cohabitation avec des urls Django classiques
)
```

Sections disponibles : `Database`, `Build`, `Auth`, `Cache`, `Email`, `Realtime`, `I18n`, `Security`, `Static`, `Media`, `Logging`, `Deploy`, `Features`, `Analytics`, `PWA`, plus `plugins`.

Le chargement suit une cascade d'environnements : `.env` → `.env.{MANGO_ENV}` → variantes `.local`, avec surcharge par variables `MANGO_*` (`MANGO_DEBUG`, `MANGO_SECRET_KEY`, …). Le générateur de settings (`mangoflow/conf/settings_generator.py`) produit l'intégralité de la configuration Django, middleware inclus. `mango settings show` affiche le résultat effectif, `mango settings export` l'exporte en `settings.py` autonome.

### Routage par fichiers

Le scanner (`mangoflow/core/router/`) parcourt `pages/` et génère les `urlpatterns` Django :

| Fichier | URL | Notes |
|---|---|---|
| `pages/index.html` | `/` | nom de route `index` |
| `pages/about.html` | `/about` | |
| `pages/blog/index.html` | `/blog` | namespace `blog:index` |
| `pages/blog/[slug].html` | `/blog/<slug>` | converter `slug` |
| `pages/users/[id].html` | `/users/<int:id>` | `int` inféré des noms contenant "id" |
| `pages/docs/[...path].html` | `/docs/<path>` | catch-all |
| `pages/(auth)/login.html` | `/login` | groupe : layout partagé, **aucun préfixe d'URL** |
| `pages/api/posts.py` | `/api/posts` | route API (fichier Python) |

Les conflits sont détectés au démarrage (`about.html` vs `about/index.html`, paramètres ambigus) avec priorité statique > int > slug > str > catch-all. Le tag `{% route 'blog:detail' slug=post.slug %}` est la version *type-safe* de `{% url %}` : il échoue avec une suggestion si la route n'existe pas.

### Récupération de données déclarative : `{% query %}`

Le **compilateur de templates** (`mangoflow/core/compiler/`) transforme les tags de données en requêtes ORM via un pipeline en 4 étapes (parsing → validation → génération → optimisation) :

```html
{% query "posts" from="blog.Post"
         filter="published=True,author=request.user"
         annotate="like_count=Count(likes)"
         order="-created_at" limit=10 cache=60 %}

{% for post in posts %}
  <h2>{{ post.title }}</h2>
  <p>par {{ post.author.name }} — {{ post.like_count }} ❤️</p>
{% endfor %}
```

- **Mini-langage d'expressions** : littéraux (`True`, `2026`, `'active'`), lookups Django (`title__icontains=search`), références `url.slug`, `request.user`, et variables de contexte.
- **`get=`** pour un objet unique (`get="slug=url.slug"` → 404 automatique).
- **Optimiseur statique** : l'analyse du template (`{{ post.author.name }}`, accès dans les boucles) injecte automatiquement `select_related`/`prefetch_related` (débrayable avec `auto_relations=False`).
- **Détection N+1 à l'exécution** en développement (`NPlusOneMiddleware`).
- **Sécurité** : modèles bloqués, `Meta.query_hidden_fields`, lookups dangereux interdits sur les champs sensibles.
- **`{% fetch 'stats' from='dashboard.get_stats' %}`** appelle une server action au rendu.
- **Cache** : `cache=N` (TTL en secondes) avec invalidation automatique par signaux `post_save`/`post_delete`.

Pour les cas non couverts, un fichier Python co-localisé prend le relais :

```python
# pages/dashboard.py — à côté de pages/dashboard.html
from mangoflow import page_context

@page_context
def context(request):
    return {"stats": compute_stats(request.user)}
```

### Composants

Les fichiers de `components/` sont auto-découverts (`components/ui/button.html` → `'button'`) :

```html
{# components/ui/card.html #}
{% prop title required %}
{% prop variant default="default" choices="default,highlight" %}

<div class="card card--{{ variant }}">
  <h3>{{ title }}</h3>
  {% slot %}{% endslot %}
</div>

{% style scoped %}
  .card { border-radius: 8px; }   /* réécrit avec un attribut data-m-* */
{% endstyle %}
```

```html
{% component 'card' title="Bienvenue" variant="highlight" %}
  <p>Contenu du slot par défaut.</p>
{% endcomponent %}
```

Props typées et validées, slots nommés (`{% slot %}`/`{% fill %}`), CSS scopé (avec `:deep()` pour traverser le scope), imbrication protégée contre la récursion. Tous les tags MangoFlow sont enregistrés comme *builtins* — **aucun `{% load %}` nécessaire**.

### Réactivité côté client : directives `x-*`

Le runtime (~TypeScript compilé, seule dépendance : [idiomorph](https://github.com/bigskysoftware/idiomorph)) apporte une réactivité inspirée d'Alpine.js / petite-vue :

```html
<div x-data="{ count: 0, open: false }">
  Compteur : <strong x-text="count">0</strong>
  <button @click="count++">+1</button>

  <button @click="open = !open">Menu</button>
  <nav x-show="open" x-transition>…</nav>

  <input x-model="search" placeholder="Rechercher…">
</div>
```

Directives : `x-data`, `x-text`, `x-html.trusted`, `x-show`, `x-if`, `x-for`, `x-model`, `x-bind:`, `x-on:` (raccourci `@`), `x-ref`, `x-init`, `x-transition`. Propriétés magiques : `$el`, `$refs`, `$store`, `$event`, `$dispatch`, `$nextTick`. Les expressions s'exécutent dans un bac à sable (pas d'`eval`, de `fetch` ni d'accès `document.*` arbitraire).

La **navigation SPA** intercepte les liens, récupère des fragments HTML (en-tête `X-MangoFlow-SPA`), applique un morphing DOM (état des inputs et éléments `data-mango-persist` préservés), restaure le scroll et utilise la View Transitions API quand elle est disponible. Le prefetch est configurable (`viewport`, survol…).

### Server Actions

Le pont client ↔ serveur, sans écrire d'API :

```python
from mangoflow import action

@action(auth_required=True, rate_limit="5/m", atomic=True)
def create_post(request, title: str, content: str, tags: list = []):
    post = Post.objects.create(author=request.user, title=title, content=content)
    return {"id": post.id, "url": f"/blog/{post.slug}"}
```

```html
<form x-action="blog.create_post"
      x-loading="disable"
      x-on:success="$dispatch('toast', 'Publié !')">
  <input name="title" required>
  <textarea name="content"></textarea>
  <button type="submit">Publier</button>
</form>
```

- Auto-découverte dans `actions/` (`blog.create_post` = `actions/blog.py::create_post`), exposées sur `POST /_mango/action/<nom>`.
- **Validation par annotations de types** (`str`, `int`, `float`, `bool`, `list`, `dict`, `Optional`, `Literal`).
- Options : `auth_required`, `permissions`, `rate_limit`, `atomic` (transaction), `timeout`, `public`.
- Côté client : `x-params`, `x-confirm`, `x-optimistic` (mise à jour optimiste), `x-on:success` / `x-on:error`.
- **Streaming** : `@action(stream=True)` transforme un générateur Python en évènements SSE — avec un mode dédié au **streaming LLM token par token** pour les interfaces de chat IA.

### Stores (état global)

L'état partagé se définit en Python et vit côté client :

```python
from mangoflow import store, mutations, computed, persist

@store
@persist                      # persiste dans localStorage
class Cart:
    items: list = []

    add = mutations.append("items")
    clear = mutations.set("items", [])

    total = computed("sum(item.price * item.qty for item in items)")
```

Les mutations déclaratives sont traduites en implémentations JavaScript natives (**aucune transpilation de code Python**), les propriétés calculées sont évaluées par un micro-DSL côté client. Accès dans les templates : `$store.cart.items`. Côté serveur, `store_update()` permet à une action de pousser un nouvel état.

### Guards et middleware de route

```python
# pages/admin/__guard.py
from mangoflow import guard
from mangoflow.core.auth.guards import require_auth, require_role

guard = require_role("admin")     # ou une fonction custom : return None | redirect(...)
```

Les guards s'exécutent **avant** la vue en cascade (racine → feuille) avec court-circuit ; les middleware de route (`__middleware.py`) enveloppent la vue et reçoivent `(request, response)`. Les layouts suivent la même cascade.

## Fonctionnalités intégrées

<details>
<summary><strong>🔐 Authentification & sécurité</strong></summary>

- Modèle `User` avec email comme identifiant (activé par `Config.Auth(enabled=True)`).
- Actions pré-câblées `auth.login` / `auth.register` / `auth.logout` + `mango generate auth` (pages login/register dans `pages/(auth)/`).
- **JWT** en pur Python (HMAC-SHA256, sans dépendance) : `POST /api/auth/token`, `/refresh`, `/revoke`, `/verify`.
- **MFA / TOTP** conforme RFC 6238, compatible Google Authenticator — en pur Python.
- **OAuth 2.0** authorization-code : Google, GitHub, OIDC générique.
- CSRF, en-têtes de sécurité, CORS intégré (`Config.Security(cors_origins=[...])` — remplace django-cors-headers).
- Verrouillage optimiste : `VersionedModel` + `ConflictError`, `ETagMiddleware` (ETags automatiques).
</details>

<details>
<summary><strong>📝 Formulaires</strong></summary>

- `{% form 'action' %}`, `{% field %}`, `{% submit %}` avec états de chargement.
- `{% model_form 'app.Model' %}` : introspection du modèle → formulaire complet.
- Validation dérivée des type hints et contraintes de modèle, projetée en attributs HTML5 (fonctionne sans JS).
- Widgets riches : `date_picker`, `color_picker`, `tags_input`, `autocomplete`, `file_upload`.
- Formsets dynamiques (ajout/suppression de lignes) et assistants multi-étapes (wizards).
</details>

<details>
<summary><strong>⚡ Temps réel (SSE, sans Django Channels)</strong></summary>

- `{% live_query %}` : re-rendu automatique quand les données changent (diffusion des signaux de modèles).
- `{% live_presence %}` : utilisateurs en ligne par canal (`/_mango/presence`).
- Endpoint `/_mango/live`, registre de souscriptions en mémoire (Redis Pub/Sub recommandé en production).
</details>

<details>
<summary><strong>🚀 Performance & rendu</strong></summary>

- **SSG / ISR** : `{# @static #}` et `{# @static revalidate=3600 #}` sur une page, `@static_paths` pour les routes dynamiques, `invalidate_page()` pour l'invalidation à la demande.
- Cache de requêtes avec invalidation par signaux ; `mango cache stats` / `clear`.
- Pipeline d'images : `ProcessedImageField` (redimensionnement, conversion, miniatures via Pillow, repli gracieux sans Pillow) ; filtre `|lazy_img`.
- Auto-hébergement des polices avec fallbacks métriques (réduction du CLS).
- `mango benchmark` pour des tests de charge HTTP rapides.
</details>

<details>
<summary><strong>🌍 i18n & l10n</strong></summary>

- `{% trans %}` / `{% blocktrans %}` en builtins, routes localisées (`/fr/blog`) si plusieurs langues.
- Détection du fuseau horaire client (cookie + `Intl`), `TimezoneMiddleware`.
- Filtres : `|currency`, `|intcomma_safe`, `|filesize`, `|timeago`.
</details>

<details>
<summary><strong>🛠 Admin & back-office</strong></summary>

- Thème admin Django modernisé (variables CSS), tableau de bord à widgets (`@register_widget`).
- **Import/export CSV & XLSX** de querysets (openpyxl optionnel), journal d'audit.
- Panneau de suivi des tâches de fond.
</details>

<details>
<summary><strong>📦 Et aussi</strong></summary>

- **PWA** : `manifest.json` + service worker générés, synchronisation en arrière-plan (file de mutations hors-ligne rejouée).
- **Feature flags** : booléens, `percentage:N` (hachage déterministe), `users:1,5,42` ; backend mémoire ou base de données ; `{% feature "x" %}…{% endfeature %}`.
- **Notifications & SMS** : API `notify`, fournisseurs Twilio / Vonage / console / mémoire, outbox de test.
- **SEO** : `{% seo %}` (title, meta, Open Graph, Twitter cards), `sitemap.xml` généré depuis le routeur, `robots.txt`, flux RSS/Atom via `@feed`.
- **Tâches de fond** : décorateur `@task`, file en mémoire pour le dev, workers via `mango workers`.
- **Monitoring** : `/health` + `/health/ready`, métriques `/_mango/metrics`, règles d'alerte avec webhooks, instantanés mémoire.
- **API** : helpers `api.paginate`, `api.respond` (négociation de contenu), sérialisation automatique modèle → JSON (champs `password|secret|token|hash` exclus par défaut).
- **Composants accessibles** : `a11y/modal`, `a11y/tabs`, `a11y/menu`, `a11y/combobox`, `a11y/toast` — WAI-ARIA, focus trap, navigation clavier complète (flèches, Home/End, type-ahead), API `MangoFlow.toast()` ; surchargeables par un composant projet du même nom.
- **Dataviz** : `{% chart %}` (Chart.js chargé paresseusement — 0 octet si la page n'a pas de graphique), `{% datatable %}` (table rendue côté serveur + pagination/recherche client), `{% export_button %}` (export CSV côté client, toutes lignes).
- **Outils de dev** : HMR complet (watcher watchdog → SSE `/_mango/hmr` → morphing DOM **avec préservation de l'état `x-data`** — un compteur à 5 reste à 5 après édition du template), overlay d'erreurs stylé avec extraits de code, django-debug-toolbar auto-configurée, génération de types TypeScript (`mango generate types`), audit d'accessibilité statique (`mango check --a11y`, panneau axe-core).
- **Plugins** : classe `Plugin` (routes, middleware, tags, settings), scaffolding `mango generate plugin`.
- **Checks custom** : décorateur `@check(name=…, severity=…)` intégré à `mango check`.
- **Utilitaires** : `geo` (haversine, bbox, GeoJSON — sans GDAL), `humanize`, `toast()`, analytics (gtag / Plausible / Matomo, respect du DNT).
</details>

## Référence CLI

CLI construite avec Typer + Rich. `mango --version` pour la version.

| Commande | Description |
|---|---|
| `mango create <nom>` | Nouveau projet (interactif) — `--template`, `--db`, `--css`, `--no-interactive` |
| `mango dev` | Serveur de développement — `--port`, `--host`, `--no-browser` |
| `mango build` | Build de production — `--analyze`, `--no-minify` |
| `mango check` | Vérifications système (routes, composants, actions, config, sécurité) — `--deploy`, `--a11y` |
| `mango routes` | Liste des routes — `--verbose`, `--json` |
| `mango generate page\|component\|action\|model\|store\|auth\|types\|plugin` | Scaffolding ciblé |
| `mango db migrate\|makemigrations\|seed\|shell\|backup\|restore` | Opérations base de données |
| `mango test [chemin]` | Tests — `--coverage`, `--min-coverage=N`, `-v` |
| `mango shell` | Shell Python (IPython si disponible) |
| `mango manage <cmd>` | Proxy vers les commandes Django |
| `mango workers` / `mango tasks list\|purge` | Workers et file de tâches |
| `mango cache stats\|clear` | Gestion du cache |
| `mango settings show\|export` | Settings Django effectifs / export en `settings.py` |
| `mango deploy --target docker\|fly\|railway\|render` | Fichiers de déploiement |
| `mango benchmark [url]` | Benchmark HTTP — `-n`, `-c` |
| `mango migrate-project` | Migration d'un projet Django existant — `--structure-only`, `--full` |
| `mango upgrade` | Détection d'APIs dépréciées — `--check`, `--apply` |
| `mango eject` | Conversion en Django vanilla (irréversible) — `--confirm` |

## Tests

MangoFlow fournit des utilitaires de test serveur qui vérifient le HTML réactif **sans navigateur** :

```python
from mangoflow.testing import ReactiveTestCase

class TestBlogPage(ReactiveTestCase):
    def test_like_button(self):
        html = self.render('{% component "like_button" post=post %}', post=self.post)
        self.assertHasDirective(html, "x-data")
        self.assertHasAction(html, "blog.like_article")
        self.assertTagCount(html, "button", 1)
```

Également : `MangoTestClient`, `ActionTestCase` (test unitaire d'actions via `RequestFactory`), `render_component`. L'intégration pytest est native (`pytest-django`), et `mango test --coverage --min-coverage=85` impose un seuil de couverture. Pour les tests E2E navigateur, utilisez Playwright en complément.

Le dépôt lui-même contient **38 fichiers de tests / 650 tests** couvrant routeur, compilateur, optimiseur, stores, composants (dont les composants a11y), actions, formulaires, auth, temps réel, HMR, dataviz, monitoring, admin et devtools.

## Déploiement

```bash
mango build                     # collecte statique, minification, analyse
mango deploy --target docker    # Dockerfile (python:3.12-slim) + docker-compose.yml
mango deploy --target fly       # fly.toml
mango deploy --target railway   # Procfile (gunicorn)
mango deploy --target render    # render.yaml
```

`mango check --deploy` valide la configuration de production avant mise en ligne.

## Architecture interne

```
mangoflow/
├── cli/            # Commandes Typer (create, dev, build, db, generate, …)
├── conf/           # Config dataclass, cascade .env, générateur de settings Django
├── core/
│   ├── router/     # Scanner de pages/, conversion en urlpatterns, détection de conflits
│   ├── compiler/   # {% query %}/{% fetch %} → ORM : parser, AST, exécuteur,
│   │               #   optimiseur select/prefetch, détection N+1, sécurité
│   ├── components/ # Registre, props, renderer, CSS scopé
│   ├── actions/    # Registre RPC, dispatch, validation par types, streaming SSE/LLM
│   ├── stores/     # @store/@persist, mutations, computed, sérialisation
│   ├── auth/       # User, guards, JWT, MFA/TOTP, OAuth
│   ├── realtime/   # SSE, souscriptions, présence
│   ├── static_gen/ # SSG / ISR
│   └── …           # cache, forms, admin, i18n, seo, pwa, features, tasks,
│                   #   monitoring, metrics, devtools, a11y, uploads, plugins…
├── runtime/        # Runtime client TypeScript (Vite) — bundles pré-compilés dans dist/
├── testing/, test/ # ReactiveTestCase, MangoTestClient, ActionTestCase
└── templatetags/   # Tags builtins (query, form, seo, route, feature, realtime…)
```

**Cycle d'une requête** : `SPAMiddleware` détecte l'en-tête `X-MangoFlow-SPA` (page complète vs fragment) → cascade de guards → middleware de route → construction du contexte (`@page_context` + compilation des `{% query %}`) → rendu avec cascade de layouts → morphing DOM côté client.

## Interopérabilité Django

MangoFlow ne vous enferme pas :

- `django_settings={...}` dans `app.config.py` injecte des settings Django bruts.
- `extra_urlpatterns=[...]` fait cohabiter des vues Django classiques.
- `mango manage <cmd>` exécute n'importe quelle commande de management.
- `mango migrate-project` adopte un projet Django existant ; `mango settings export` matérialise les settings ; `mango eject` restitue un projet Django vanilla complet.

## État du projet

⚠️ **Pré-alpha (v0.1.0).** L'API peut changer sans préavis ; ne pas utiliser en production.

- **293 / 300 items** du cahier des charges implémentés (97,7 %), 650 tests passants.
- Les 3 items restants sortent du périmètre de ce dépôt : extension VS Code + LSP (repo séparé), tests E2E Playwright (binaires navigateurs), plugin multi-tenancy `mangoflow-tenants` (repo séparé).
- Documents de conception (en français) à la racine : `MangoFlow_Cahier_des_Charges_v1.0.md` (spécification complète), `Analyse_Concurrentielle_NextJS.md`, `REMAINING_ITEMS.md` (suivi détaillé).

### Développer sur le framework

```bash
git clone https://github.com/MangoFlow-SPA/mango-flow.git
cd mango-flow
pip install -e ".[dev]"
pytest                          # suite de tests du framework

# Runtime client (uniquement si vous modifiez runtime/src/) :
cd mangoflow/runtime && npm install && npm run build:all
```

Lint : `ruff` (ligne 100, cible py312).

## Licence

[MIT](LICENSE) © MangoFlow Team
