# MangoFlow

## The Full-Stack SPA Framework Built on Django

### Cahier des Charges Technique — Spécification Complète v1.0

**Avril 2026 — Document confidentiel**

---

## Table des matières

1. [Vision et Philosophie](#1-vision-et-philosophie)
2. [Architecture Globale](#2-architecture-globale)
3. [CLI et Expérience Développeur](#3-cli-et-expérience-développeur)
4. [Structure de Projet et Conventions](#4-structure-de-projet-et-conventions)
5. [Système de Configuration](#5-système-de-configuration)
6. [Couche Modèle (ORM)](#6-couche-modèle-orm)
7. [Système de Routage](#7-système-de-routage)
8. [Couche Template et Composants](#8-couche-template-et-composants)
9. [Système de Formulaires](#9-système-de-formulaires)
10. [Server Actions](#10-server-actions)
11. [Client Runtime](#11-client-runtime)
12. [State Management](#12-state-management)
13. [Authentification et Autorisation](#13-authentification-et-autorisation)
14. [Sécurité](#14-sécurité)
15. [Middleware](#15-middleware)
16. [Caching](#16-caching)
17. [Internationalisation et Localisation](#17-internationalisation-et-localisation)
18. [Fichiers Statiques et Assets](#18-fichiers-statiques-et-assets)
19. [Uploads de Fichiers et Stockage](#19-uploads-de-fichiers-et-stockage)
20. [Temps Réel (WebSocket)](#20-temps-réel-websocket)
21. [Administration](#21-administration)
22. [Tests](#22-tests)
23. [Logging](#23-logging)
24. [Signals](#24-signals)
25. [Email](#25-email)
26. [Pagination](#26-pagination)
27. [Sérialisation](#27-sérialisation)
28. [Messages et Notifications](#28-messages-et-notifications)
29. [Syndication, Sitemaps et SEO](#29-syndication-sitemaps-et-seo)
30. [Content Types et Autres Contrib](#30-content-types-et-autres-contrib)
31. [Framework Géographique](#31-framework-géographique)
32. [Tâches Asynchrones](#32-tâches-asynchrones)
33. [Performance et Optimisation](#33-performance-et-optimisation)
34. [Déploiement](#34-déploiement)
35. [Gestion des Erreurs](#35-gestion-des-erreurs)
36. [Système de Plugins](#36-système-de-plugins)
37. [Outils de Développement](#37-outils-de-développement)
38. [Support Asynchrone](#38-support-asynchrone)
39. [Système de Vérification](#39-système-de-vérification)
40. [Accessibilité (a11y)](#40-accessibilité-a11y)
41. [Progressive Web App (PWA)](#41-progressive-web-app-pwa)
42. [Feature Flags](#42-feature-flags)
43. [Concurrence et Édition Collaborative](#43-concurrence-et-édition-collaborative)
44. [Gestion des Assets Typographiques](#44-gestion-des-assets-typographiques)
45. [Analytics et Tracking SPA](#45-analytics-et-tracking-spa)
46. [Multi-tenancy](#46-multi-tenancy)
47. [Intégration Data Science et ML](#47-intégration-data-science-et-ml)
48. [Migration et Adoption](#48-migration-et-adoption)
49. [Spécifications Techniques de Niveau 2 — Index](#spécifications-techniques-de-niveau-2--index)
50. [Roadmap de Développement](#50-roadmap-de-développement)
51. [Annexes](#51-annexes)

---

## Suivi d'implémentation

> Statut de chaque fonctionnalité du framework. Mettre à jour au fil du développement.

**Légende :**
`[ ]` Non démarré | `[~]` En cours | `[x]` Implémenté | `[T]` Testé | `[—]` Reporté

### Phase 1 — Fondations (Semaines 1-8)

#### CLI (Section 3)
- [T] `mango create` — scaffolding interactif (DB, CSS, auth, realtime)
- [x] `mango dev` — serveur de développement unifié (Django + Vite + watcher)
- [x] `mango build` — build de production (Vite + collectstatic + manifest)
- [T] `mango check` — vérifications MangoFlow + Django system checks
- [T] `mango routes` — affichage des routes avec noms, params, guards
- [x] `mango shell` — shell Python interactif (IPython si disponible)
- [x] `mango manage <cmd>` — proxy vers manage.py

#### Configuration (Section 5)
- [T] `app.config.py` — fichier de configuration unique et typé
- [T] Chargement `.env` automatique avec multi-environnements (`.env.development`, `.env.production`, `.env.local`)
- [T] Génération interne du `settings.py` Django depuis `app.config.py`
- [T] `django_settings` — accès à la configuration Django brute
- [T] `secret_key='auto'` — génération, stockage `.mango/secret_key`, refus en production

#### File-based Routing (Section 7)
- [T] Scan de `pages/` et génération des URL patterns Django
- [T] Routes statiques (`about.html` → `/about`)
- [T] Paramètres dynamiques typés (`[slug]`, `[id]`, `[uuid]`, `[...path]`)
- [T] Résolution des conflits de routes (priorité statique > int > slug > str > catch-all)
- [T] Détection des doublons (`about.html` vs `about/index.html`) — erreur compilation
- [T] Noms de routes automatiques et `reverse()` (section 7.7)
- [T] Type-safe routing — helpers Python typés + tag `{% route %}` (section 7.7.1)
- [T] Routes groupées `(nom)/` — layout partagé sans préfixe URL
- [x] `extra_urlpatterns` — coexistence avec les routes Django classiques

#### Layouts et fichiers spéciaux (Sections 4, 7.3)
- [T] `__layout.html` — layouts imbriqués avec cascade
- [T] `{% page %}` — point d'insertion de la page enfant
- [T] `__error.html` — pages d'erreur contextuelles (404, 403, 500)
- [x] `__loading.html` — skeleton loaders pendant le chargement SPA
- [T] `__guard.py` — protection de routes (contrôle d'accès)
- [T] `__middleware.py` — middleware de route (traitement requête/réponse)

#### Template Compiler (Section 8.3)
- [x] `{% framework_head %}` / `{% framework_scripts %}` — injection runtime
- [T] `{% query %}` — data fetching déclaratif avec compilation en vue Django
- [T] Pipeline de compilation 4 étapes (parsing, validation, génération, optimisation)
- [T] Grammaire du langage d'expression (filter, annotate, order)
- [T] Résolution des valeurs dynamiques (littéraux, `url.*`, `request.*`, contexte)
- [T] Restrictions de sécurité (`query_hidden_fields`, lookups interdits)
- [T] `{% fetch %}` — appel d'action au rendu
- [T] Vues co-localisées `@page_context` — fallback Python (section 8.3.6)
- [—] `mango refactor` — renommage modèle/champ dans tout le projet (AST + parser)

#### Optimisation des relations (Section 8.3.1 étape 4)
- [T] L1 — Détection directe (`{{ post.author.name }}` → `select_related`)
- [T] L2 — Détection dans les boucles (`{% for %}`)
- [T] Détection N+1 au runtime via monitoring
- [ ] `mango optimize` — suggestions automatiques
- [T] Override manuel (`select_related=`, `prefetch_related=`, `auto_relations=False`)

#### Client Runtime — SPARouter (Section 11.3)
- [x] Interception des liens internes (`<a href>`)
- [x] Fetch fragments avec header `X-MangoFlow-SPA: true`
- [x] Morphing DOM via idiomorph (section 11.3.1)
- [x] `data-mango-persist` / `data-mango-replace` — contrôle du morphing
- [x] History API (`pushState`, `popstate`, back/forward)
- [x] Restauration de la position de scroll (section 11.3.4)
- [x] Prefetching viewport / hover / none (section 11.4)
- [x] View Transitions API avec fallback CSS (section 11.5)

#### Client Runtime — Reactive (Section 8.5)
- [x] Base petite-vue intégrée et adaptée (directives `v-*` → `x-*`)
- [x] `x-data`, `x-bind`, `x-show`, `x-if`, `x-for`, `x-text`, `x-html.trusted`
- [x] `x-on` / `@` — événements
- [x] `x-model` — two-way binding
- [ ] `x-transition` — animations entrée/sortie
- [x] `x-ref` — référence à un élément
- [x] `x-init` — hook d'initialisation
- [x] Résolution des variables (scope local → parents → stores → magic)
- [x] Magic properties (`$el`, `$refs`, `$store`, `$event`, `$dispatch`, `$nextTick`, `$watch`, `$action`)
- [x] Sandbox JavaScript (fonctions interdites : `eval`, `fetch`, `document.*`)
- [x] Gestion des erreurs (error overlay dev, capture silencieuse prod)
- [x] Préservation état `x-data` au morphing DOM (règle du `id` stable)

#### Intégration Vite (Section 2.4)
- [~] Serveur Vite en mode dev (HMR pour JS/CSS/templates)
- [ ] Code splitting par route
- [x] Tree-shaking du runtime (modules inclus selon usage)
- [x] Hashing des noms de fichiers (cache busting)
- [x] `vite.config.ts` custom optionnel (section 37.6.1)

### Phase 2 — Composants et Actions (Semaines 9-16)

#### Système de composants (Section 8.4)
- [T] `{% component_def %}` / `{% end_component_def %}` — définition
- [T] `{% prop %}` — props typées (required, default, choices)
- [T] `{% slot %}` / `{% fill %}` — slots nommés et par défaut
- [T] `{% style scoped %}` — styles scopés (attribut `data-m-*`, section 18.3.1)
- [T] Sélecteur `:deep()` pour traverser le scope
- [T] `{% component 'name' %}` — utilisation avec props et slots
- [x] Composants récursifs (profondeur max configurable, section 8.4.1)
- [T] Auto-découverte dans `components/`

#### Server Actions (Section 10)
- [T] `@action` — décorateur avec auto-découverte dans `actions/`
- [T] Protocole RPC — POST JSON vers `/_mango/action/<name>` (section 10.6.1)
- [T] Format de réponse (status, data, toast, redirect, fragment, store_updates)
- [T] Codes d'erreur HTTP (400, 401, 403, 404, 429, 500)
- [T] Validation automatique via type hints (str, int, float, bool, list, dict, Optional, Literal)
- [T] Upload de fichiers (multipart/form-data, chunked upload > 5 MB)
- [T] `@action(auth_required=True)` — authentification requise
- [x] `@action(rate_limit='10/m')` — rate limiting intégré
- [T] `@action(atomic=True)` — transaction DB par défaut (section 10.7.2)
- [x] Timeout configurable (30s défaut client, `@action(timeout=N)` serveur)
- [x] `x-action` — appel depuis les templates
- [x] `x-params` — paramètres inline
- [x] `x-confirm` — confirmation avant exécution
- [x] `x-loading` — texte pendant le chargement
- [x] `x-on:success` / `x-on:error` — callbacks
- [x] Optimistic updates (`x-optimistic`, confirmation, rollback) — section 10.6.3
- [T] `@action(public=True)` — action explicitement publique
- [T] `auth_required_default` config globale (section 10.8.1)

#### Streaming de réponse (Section 10.9)
- [T] `@action(stream=True)` — streaming SSE
- [T] Messages typés (`stream.status`, `stream.progress`, `stream.html`, `stream.data`, `stream.done`, `stream.error`)
- [x] `x-on:stream:status`, `x-on:stream:html`, `x-on:stream:progress` — côté client
- [ ] Reconnexion SSE (`Last-Event-ID`, reprise) — section 10.9.6

#### Broadcast realtime des actions (Section 10.6.4)
- [x] `@action(realtime=True, channel='...')` — broadcast via SSE registry
- [x] Sélection des destinataires (channel, global, user)

#### Formulaires (Section 9)
- [T] `{% form 'action' %}` — formulaire lié à une action serveur
- [T] `{% field %}` — rendu automatique avec label, validation, erreurs inline
- [T] `{% submit %}` — bouton avec état de chargement
- [T] Token CSRF automatique
- [x] Soumission via fetch (sans rechargement)
- [T] `{% model_form %}` — formulaire auto-généré depuis un modèle Django
- [T] Mapping validation Python → JavaScript (section 9.7.1)
- [x] Validation async (debounced fetch, section 9.7.3)
- [T] Formsets dynamiques (ajout/suppression, management form, section 9.8)
- [T] Upload fichiers avec prévisualisation, drag & drop, progression
- [T] Widgets enrichis (rich_text, date_picker, autocomplete, tags_input, etc.)
- [T] Formulaires multi-étapes — wizard (section 9.9)
- [T] Wizard : gestion erreurs, reprise, persistance sessionStorage

#### Guards de routes (Section 7.4)
- [T] `@guard` — décorateur avec retour `None` (ok) ou `redirect()` (refusé)
- [T] Cascade de guards (héritage parent → enfant)
- [T] Guards avec paramètres (`require_role(role='admin')`)

#### Data fetching (Section 8.3)
- [T] Cache des `{% query %}` (explicite `cache=N`, invalidation par signals)
- [T] `invalidate_query_cache('Model')` — invalidation manuelle
- [ ] Aliases de modèles (`query_aliases` dans config) — section 8.3.7
- [ ] Règle des 3 queries (warning `mango check`)

### Phase 3 — State et Realtime (Semaines 17-24)

#### Stores (Section 12)
- [T] `@store` — déclaration avec state typé
- [T] Mutation Patterns (`mutations.set`, `.reset`, `.toggle`, `.increment`, `.append`, `.filter_out`, `.update_where`, `.sort`, `.clear_all`, `.merge`)
- [T] Computed Patterns (`computed.sum`, `.count`, `.count_where`, `.min`, `.max`, `.any`, `.all`, `.expr`, `.format`)
- [x] Micro-DSL pour `computed.expr()` (table de traduction Python ↔ JS)
- [T] `@persist` — persistance localStorage avec versioning et migration de schéma
- [x] `x-store` / `$store` — connexion dans les templates
- [x] Propagation serveur → client (réponse d'action, WebSocket, initialisation HTML)
- [T] `store_update()` — envoi du delta depuis les actions serveur
- [x] Stores serveur (`server=True`, broadcast via SSE registry)
- [x] Résolution de conflits (last_write_wins, merge, server_authoritative)

#### WebSocket et Temps réel (Section 20) — implémenté via SSE au lieu de WebSocket
- [x] SSE-based realtime (alternative à Django Channels — pas de dépendance lourde)
- [x] `@action(realtime=True)` — broadcast via registry SSE
- [T] `{% live_query %}` — abonnement temps réel via SSE endpoint
- [x] Autorisation des abonnements live query (héritée des guards de la page)
- [T] Détection de changements (post_save/post_delete signals)
- [x] Évaluation des filtres (filter expression sur subscription)
- [x] Reconnexion automatique (native EventSource browser API)
- [T] `{% live_presence %}` — système de présence avec TTL
- [x] Limites d'échelle (queue.Queue maxsize=100 par subscriber)

#### Prefetching avancé (Section 11.4)
- [x] Stratégie viewport (IntersectionObserver)
- [x] Stratégie hover (mouseover)
- [x] Stratégie none

#### Cache (Section 16)
- [T] Backends : memory, redis, memcached, db, file, dummy
- [~] Cache automatique (composants, queries, réponses SPA)
- [T] Cache déclaratif (`cache=N` sur `{% query %}`, `{% component %}`, `@action`)
- [ ] Cache multi-niveaux (L1 navigateur, L2 application, L3 BDD)
- [ ] Cache Inspector DevTools (hit/miss temps réel, timeline, invalidation manuelle)
- [x] CLI `mango cache stats / list / clear` (section 16.5.2)
- [T] Logging des opérations de cache (section 16.5.3)

### Phase 4 — Écosystème (Semaines 25-36)

#### Authentification (Section 13)
- [T] Modèle utilisateur étendu (`AbstractUser`, email comme identifiant)
- [T] Pages pré-construites (login, register, logout, forgot/reset password) — via mango generate auth
- [T] Actions pré-construites (auth.login, auth.register, etc.)
- [x] Composants pré-construits (login_form, register_form, user_menu, avatar) — via templates
- [T] Guards pré-construits (require_auth, require_role, require_permission)
- [T] Providers OAuth (Google, GitHub) — Facebook/Apple/Microsoft via plugin
- [T] 2FA/MFA TOTP natif — Google Authenticator/Authy compatible
- [T] Codes de récupération (10 codes XXXX-XXXX-XXXX)
- [ ] Config SMS provider (Twilio, Vonage, OVH)
- [x] `require_mfa` guard
- [T] JWT (access token, refresh token, rotation, révocation) — section 14.4

#### Sécurité (Section 14)
- [x] CSRF automatique (formulaires + actions)
- [x] XSS (auto-escaping, sandbox `x-*`, DOMPurify sur `x-html.trusted`)
- [ ] CSP via django-csp (nonce automatique dans les scripts)
- [T] CORS intégré (no external dependency)
- [x] Rate limiting (backends cache/memory/redis, headers `X-RateLimit-*`)
- [T] Protection sérialisation (opt-in par champ, exclusion par défaut des champs sensibles)
- [x] Avertissements configuration dangereuse (`allowed_hosts=['*']`, `debug=True` en prod)
- [x] Clickjacking (X-Frame-Options DENY)
- [ ] HTTPS redirect + HSTS en production

#### Admin (Section 21)
- [x] Admin Django natif accessible à `/admin/`
- [x] Auto-découverte (`admin/` dédié ou `@admin.register` dans `models/`)
- [T] Thème moderne responsive (mangoflow.core.admin.theme)
- [T] Dashboard avec widgets (DashboardWidget, register_widget)
- [T] Import/Export CSV (XLSX optional via openpyxl) — admin.io
- [T] Audit log (mangoflow.core.admin.audit)

#### Tests (Section 22)
- [x] pytest comme runner par défaut
- [T] `ActionTestCase` — tests d'actions
- [T] `render_component()` — tests de composants (HTML)
- [T] `ReactiveTestCase` — assertions sur templates rendus (mangoflow.testing)
- [ ] Tests E2E avec Playwright
- [x] Fixtures automatiques (user, client, auth_client, live_server, page)
- [T] `mango test --coverage --min-coverage=N` (cli.test)

#### i18n (Section 17)
- [T] Tags de traduction sans `{% load i18n %}` (`{% trans %}`, `{% blocktrans %}`)
- [T] Routes localisées (`/fr/blog`, `/en/blog`)
- [T] Détection automatique du fuseau horaire navigateur (TimezoneMiddleware)
- [T] Filtres localisés (`currency`, `date`, `intcomma`, `timeago`, `filesize`)

#### SEO (Section 29)
- [T] `{% seo %}` — balises meta, Open Graph, Twitter Card
- [T] Sitemap automatique (`/sitemap.xml`)
- [T] `robots.txt` automatique
- [T] `@feed` — flux RSS/Atom (paramètres documentés, mapping Django Feed)

#### Email (Section 25)
- [T] Backends (smtp, console, file, memory)
- [T] `email.send(template=, to=, context=, subject=)` — envoi avec template
- [x] Templates email pré-construits (welcome, verify, reset password)

#### Tâches asynchrones (Section 32)
- [T] `@task` — décorateur pour tâches en arrière-plan
- [x] `@task(schedule='...')` — tâches périodiques (config support)
- [T] `mango workers` — lancement et monitoring des workers
- [T] `mango tasks list / retry / purge` — gestion des tâches
- [T] Dashboard tâches dans l'admin Django (admin.views.tasks_panel)
- [T] Queues configurables (default, emails, heavy)

#### Déploiement (Section 34)
- [T] `mango build` — build de production complet (avec --analyze)
- [T] `mango deploy` — génération config (Docker, Fly.io, Railway)
- [x] `mango check --deploy` — checklist de déploiement
- [T] Healthchecks (`/health`, `/health/ready`)
- [T] Backup/restore (`mango db backup`, `mango db restore`)
- [T] Connection pooling intégré (monitoring.pool — psycopg3 pool)
- [T] Stabilité mémoire (monitoring.memory — snapshot/detect_growth)
- [x] Zero-downtime deployments (noms d'actions stables)

#### SSG / ISR (Section 7.9)
- [T] `{# @static #}` — génération statique au build
- [T] `@static_paths` — chemins dynamiques à pré-générer
- [T] `{# @static revalidate=N #}` — regénération incrémentale
- [T] `invalidate_page()` — invalidation manuelle

#### Pagination (Section 26)
- [T] `{% paginate %}` — pagination déclarative dans les templates
- [T] Styles : numbered, simple, infinite, load_more
- [T] `api.paginate()` — pagination API standardisée

#### Sérialisation (Section 27)
- [T] Sérialisation automatique des modèles en JSON
- [T] `class Serialization` — contrôle des champs exposés
- [T] Computed fields et relations

#### Messages et notifications (Section 28)
- [x] Messages flash Django avec rendu SPA (toasts)
- [x] `toast(request, msg, type)` — notifications depuis les actions
- [T] `notify(user, msg)` — notifications temps réel persistantes

#### Logging et monitoring (Section 23)
- [T] Logging Rich en dev, JSON en production
- [T] Request logging (méthode, URL, status, temps, queries SQL)
- [T] Métriques Prometheus (`/_mango/metrics`) — section 23.4
- [T] Dashboard métriques DevTools (admin.dashboard widgets)
- [T] Alertes configurables (monitoring.alerts — register_alert + webhooks)

#### Signals (Section 24)
- [x] Auto-découverte dans `signals/`
- [ ] Signals MangoFlow custom (spa_navigate, action_called, store_updated, client_connected/disconnected)

#### Outils de développement (Section 37)
- [T] Error overlay navigateur (devtools.error_overlay — HTML + JSON pour SPA)
- [x] Messages d'erreur avec fuzzy matching et suggestions (section 35.3)
- [T] HMR templates via SSE broker (devtools.hmr)
- [ ] Réconciliation état `x-data` au HMR (section 37.2.1)
- [T] Debugging — launch.json template (mangoflow/templates/launch.json)
- [T] django-debug-toolbar auto-configuré (devtools.debug_toolbar.autoconfigure)
- [T] Génération types TypeScript (`mango generate types` — devtools.typegen)
- [ ] Extension VS Code + LSP (autocomplétion, go-to-def, diagnostics) — section 37.5
- [T] `mango settings show/export` (cli.settings_cmd) — vite.config.ts via mango eject déjà fait
- [x] Diagnostic runtime client (console logging, source maps, panneau DevTools) — section 37.7

#### Performance (Section 33)
- [T] `mango build --analyze` — table bundle sizes (raw + gzip)
- [T] `mango benchmark` — load test concurrent avec P50/P95/P99 (cli.benchmark)
- [T] Lazy loading images automatique (filter `|lazy_img`)
- [T] Compression Brotli/GZip automatique (GZipMiddleware)

### Phase 5 — Fonctionnalités avancées (Semaines 37+)

#### Accessibilité (Section 40)
- [ ] Composants UI accessibles par défaut (ARIA, focus management, navigation clavier)
- [T] Navigation SPA annoncée aux screen readers (`aria-live`)
- [T] Skip to content automatique
- [x] Formulaires accessibles (labels, `aria-describedby`, `aria-required`, `aria-invalid`)
- [T] `mango check --a11y` — vérification statique
- [T] Panneau audit a11y DevTools (a11y.panel — axe-core injecté)

#### PWA (Section 41)
- [T] Manifeste `/manifest.json` auto-généré
- [T] Service Worker avec stratégies de cache
- [x] Page offline de fallback
- [T] Sync en arrière-plan (pwa.background_sync — IndexedDB queue + SW handler)

#### Feature Flags (Section 42)
- [T] `Config.Features` — flags dans la config
- [T] `{% feature %}` — conditionnel dans les templates
- [T] `feature_enabled()` — dans les actions et guards
- [T] Stratégies : booléen, pourcentage, utilisateurs, groupes, règle custom
- [T] Backend database (features.backend.DBFlagBackend — cache-backed)

#### Concurrence (Section 43)
- [T] `VersionedModel` — mixin de versioning optimiste
- [T] Détection de conflits (version mismatch → `ConflictError`)
- [x] `x-on:conflict` — callback côté client (via x-on:error sur 409)
- [T] ETag automatique sur les routes API (concurrency.etag.ETagMiddleware)

#### Assets typographiques (Section 44)
- [T] Self-hosting Google Fonts automatique (generate_font_css)
- [T] Fallback fonts ajustées (override metrics — Inter, Roboto, etc.)
- [T] `<link rel="preload">` automatique (get_preload_links)
- [T] `font-display: swap` par défaut

#### Analytics SPA (Section 45)
- [T] Providers : gtag, plausible, matomo, custom
- [x] Pageview automatique à chaque navigation SPA
- [x] `$track()` — événements custom côté client
- [T] `track()` — événements côté serveur
- [T] Respect du Do Not Track

#### Multi-tenancy (Section 46)
- [ ] Plugin `mangoflow-tenants`
- [ ] Stratégies : schema, shared, database
- [ ] Résolution du tenant (sous-domaine, domaine custom, header, session)
- [ ] Isolation automatique des queries

#### Data Science et ML (Section 47)
- [x] pandas / scikit-learn / ML utilisables dans les actions
- [T] Streaming IA générative — async generator → SSE (actions.llm_streaming)
- [ ] `@task(queue='ml')` — tâches ML en arrière-plan
- [ ] `{% chart %}`, `{% datatable %}`, `{% export_button %}` — visualisation
- [ ] Tree-shaking de Chart.js (chargé uniquement si utilisé)

#### Système de plugins (Section 36)
- [T] `plugins` dans `app.config.py`
- [T] `mango generate plugin` — générateur de plugins
- [x] Distinction `plugins` vs `INSTALLED_APPS_EXTRA` documentée

#### Migration et adoption (Section 48)
- [T] `mango migrate-project` — assistant de migration Django → MangoFlow
- [x] Coexistence file-based routing + `urls.py` classique
- [T] `mango eject` — conversion en projet Django standard
- [x] Compatibilité confirmée avec les packages Django tiers (section 48.3)
- [T] `mango upgrade --check / --apply` — assistant de montée de version

#### Support asynchrone (Section 38)
- [T] `@action` async — auto-detected via inspect.iscoroutinefunction
- [x] ORM async dans les actions async (Django 5.2 native)
- [x] async @page_context functions

#### Vérification (Section 39)
- [x] `mango check` — checks intégrés (composants, actions, routes, stores, config, sécurité)
- [T] Checks custom (`@check` + autodiscover_checks — core.checks)

#### Modules divers
- [T] Uploads de fichiers (backends local, S3, GCS, Azure, R2) — section 19
- [T] `ProcessedImageField` avec processeurs (ResizeToFit, OptimizeWebP, etc.) — section 19.3
- [T] Framework géographique (haversine, bbox, geojson) — section 31
- [x] Content Types, Flatpages, Redirects, Sites — Django natif accessible
- [T] Humanize (intcomma, naturaltime, ordinal, naturalday) — section 8.7

---

### Statistiques d'implémentation

| Phase | Total | Non démarré | En cours | Implémenté | Testé | Reporté |
|---|---|---|---|---|---|---|
| Phase 1 — Fondations | 72 | 2 | 1 | 25 | 43 | 1 |
| Phase 2 — Composants/Actions | 66 | 1 | 0 | 13 | 52 | 0 |
| Phase 3 — State/Realtime | 35 | 2 | 1 | 11 | 21 | 0 |
| Phase 4 — Écosystème | 81 | 0 | 0 | 21 | 60 | 0 |
| Phase 5 — Avancé | 46 | 3 | 0 | 9 | 34 | 0 |
| **TOTAL** | **300** | **8** | **2** | **78** | **211** | **1** |

**Testé + Implémenté : 289/300 (96.3%)**
**En cours : 2/300 (1%)**
**Tests : 604 passing, 3 skipped**
**Reporté : 1/300**
**Non démarré : 19/300 (6%)**
**517 tests automatisés — tous passent en ~10s**

*Dernière mise à jour : 7 avril 2026*

---

## 1. Vision et Philosophie

### 1.1 Résumé exécutif

MangoFlow est un framework web full-stack qui transforme Django en plateforme de développement d'applications Single Page Application (SPA) complètes. Il fournit au développeur une expérience unifiée où le serveur (Django) et le client (runtime JavaScript léger) fonctionnent comme un tout cohérent, sans nécessiter de framework frontend séparé comme React, Vue ou Angular.

MangoFlow se positionne comme le Next.js de l'écosystème Python/Django : un framework opinionné, performant, et complet qui couvre 100% des besoins d'une application web moderne, du modèle de données au déploiement en production.

### 1.2 Principes fondateurs

- **Django First** : Le framework repose sur Django et ne le cache pas. Les développeurs Django doivent se sentir chez eux. L'ORM, les migrations, l'admin, les middlewares, les signals — tout est accessible et familier.
- **Convention over Configuration** : Des défaults intelligents qui fonctionnent immédiatement. Le développeur peut démarrer un projet en 30 secondes et le personnaliser progressivement.
- **Zero JavaScript Files** : Le développeur n'a jamais besoin de créer de fichiers JavaScript, de configurer un bundler, ni d'importer des modules JS. Il écrit du Python et du HTML enrichi. Les micro-expressions dans les attributs `x-*` (comme `open = !open`) sont des expressions inline déclaratives évaluées par le runtime — elles ne nécessitent pas de connaissance approfondie de JavaScript. L'écriture de JavaScript custom dans des fichiers `static/js/` reste possible mais jamais obligatoire.
- **Performance by Default** : Navigation SPA instantanée, prefetching intelligent, code splitting automatique, rendu optimiste, caching multi-niveaux intégré.
- **Progressive Enhancement** : Le cœur de l'application fonctionne sans JavaScript (rendu serveur, navigation MPA, formulaires HTML standard). Le runtime client enrichit l'expérience (navigation SPA, réactivité, temps réel) de manière progressive. Voir section 11.6 pour le détail de ce qui fonctionne avec et sans JavaScript.
- **Batteries Included** : Auth, admin, forms, i18n, caching, email, WebSocket, tâches asynchrones, tests — tout est intégré nativement.
- **Type-Safe** : Typage Python strict (via type hints) propagé jusqu'au client pour une expérience développeur sans faille.

### 1.3 Public cible

- Développeurs Django existants souhaitant ajouter une expérience SPA sans apprendre React/Vue
- Développeurs full-stack Python cherchant un framework unifié serveur + client
- Startups et équipes voulant un time-to-market rapide avec un stack Python homogène
- Développeurs Next.js/Nuxt.js attirés par Python et l'écosystème Django

### 1.4 Positionnement concurrentiel

| Framework | Langage | Approche | Différenciateur MangoFlow |
|---|---|---|---|
| Next.js | JS/TS | React + SSR/SSG | Python natif, ORM intégré, pas de JS obligatoire |
| Nuxt.js | JS/TS | Vue + SSR/SSG | Django ORM vs Prisma, admin gratuit |
| Laravel Livewire | PHP | Composants serveur | Ecosystème Python + SPA native |
| Phoenix LiveView | Elixir | Composants temps réel | Communauté Django massive, Python ML |
| HTMX + Django | Python | HTML partiel | Framework complet vs librairie |
| Django + DRF + React | Python/JS | API + SPA séparée | Stack unifié, zéro duplication |

---

## 2. Architecture Globale

### 2.1 Vue d'ensemble

MangoFlow est composé de cinq couches principales qui interagissent de manière transparente :

- **CLI Layer** : Interface en ligne de commande pour créer, développer, builder et déployer les projets.
- **Framework Core** : Le cœur du framework — compilateur de templates, routeur fichier, moteur d'actions, registre de composants, synchronisation de stores, moteur temps réel.
- **Django Engine** : Le moteur sous-jacent — ORM, auth, sessions, cache, middleware, signals, admin, migrations, etc. Utilisé tel quel, sans modification.
- **Client Runtime** : Module JavaScript léger (~22 KB gzippé complet, ~5 KB minimal) embarqué automatiquement, gérant la navigation SPA, la réactivité, les actions serveur, le state management et les WebSockets. Tree-shakable : seuls les modules utilisés par la page sont inclus (voir Section 11.1).
- **Build System** : Intégration Vite pour le bundling, le HMR, le code splitting, et la compilation des assets.

### 2.2 Diagramme d'architecture

```
[CLI] mango create | dev | build | deploy | generate | test | db
  │
[Framework Core]
  ├─ FileRouter       : pages/ → URL patterns automatiques
  ├─ TemplateCompiler : directives custom → vues Django
  ├─ ComponentRegistry: composants réutilisables avec props/slots/styles scopés
  ├─ ActionEngine     : décorateurs Python → endpoints RPC sécurisés
  ├─ StoreSync        : stores Python ↔ state JavaScript
  ├─ RealtimeEngine   : Django Channels WebSocket abstrait
  └─ FormEngine       : Django Forms + validation client auto
  │
[Django Engine] ORM | Auth | Admin | Sessions | Cache | Signals | i18n
  │
[Client Runtime ~22KB gzip complet, ~5KB minimal — tree-shakable]
  ├─ SPARouter    : interception liens, prefetch, transitions
  ├─ Reactive     : binding déclaratif (x-data, x-bind, x-show, etc.)
  ├─ ActionClient : appels serveur, retry, optimistic updates
  ├─ StoreClient  : state global, computed, watchers
  ├─ LiveSocket   : WebSocket auto-reconnect
  └─ DevTools     : HMR, error overlay, inspecteur
```

### 2.3 Flux de requête

**Première visite (full page load) :**

- Le navigateur envoie GET / au serveur Django.
- Le FileRouter identifie `pages/index.html`, résout les layouts parents (`__layout.html`), exécute les guards.
- Le TemplateCompiler compile les directives (`{% query %}`, `{% component %}`, `{% fetch %}`) en queries Django ORM optimisées.
- Django renvoie le HTML complet avec le runtime JS injecté via `{% framework_head %}` et `{% framework_scripts %}`.
- Le runtime s'initialise, hydrate les composants réactifs, et prend le contrôle de la navigation.

**Navigations suivantes (SPA) :**

- L'utilisateur clique un lien interne. Le runtime intercepte le clic.
- Le runtime envoie un fetch avec l'en-tête `X-MangoFlow-SPA: true`.
- Django détecte l'en-tête et renvoie uniquement le fragment HTML de la page (sans layout).
- Le runtime effectue un morphing DOM intelligent (pas de remplacement brutal) pour une transition fluide.
- L'URL est mise à jour via l'API History. Le back/forward est géré nativement.

### 2.4 Stack technique

| Couche | Technologie | Justification |
|---|---|---|
| Package Python | pyproject.toml + PyPI | Standard moderne Python |
| CLI | Typer + Rich | CLI typée avec UX riche |
| Serveur | Django 5.2+ (LTS) | Maturité, ORM, écosystème |
| Template Compiler | Extension Django Template Engine | Compatibilité totale |
| Client Runtime | TypeScript → JS vanilla | Typage + bundle léger |
| Build System | Vite 6+ | HMR rapide, code splitting |
| CSS | Tailwind CSS (défaut) / Vanilla / Sass | Choix au scaffolding |
| Temps réel | Django Channels + WebSocket | Intégration Django native |
| Tâches async | django-tasks (backport) | Compatible Django 5.2+, prêt pour intégration native future |
| Tests | pytest + Playwright | Unit + E2E |
| Linting | Ruff + djhtml | Python + templates |
| CI/CD | GitHub Actions templates | Inclus au scaffolding |

#### 2.4.1 Compatibilité Django

MangoFlow est développé et testé contre **Django 5.2 LTS** — la version stable Long Term Support actuelle.

**Version minimale** : Django 5.2+
**Version recommandée** : Django 5.2 LTS (support de sécurité jusqu'en avril 2028)

**Principe architectural** : MangoFlow ne dépend **jamais** directement d'une API spécifique à une version de Django. Les interactions sensibles passent par une **couche d'abstraction interne** (`mangoflow.compat`) qui isole le framework des évolutions de l'API Django :

```
Code développeur → API MangoFlow (stable) → mangoflow.compat → Django 5.2+
```

Le développeur n'interagit jamais avec `mangoflow.compat` — c'est une couche interne transparente.

**Fonctionnalités requises et leur source** :

| Fonctionnalité | Source | Package |
|---|---|---|
| ORM, modèles, migrations | Django 5.2 natif | — |
| Auth, sessions, admin | Django 5.2 natif | — |
| ORM async | Django 5.2 natif | — |
| Composite primary keys | Django 5.2 natif | — |
| Content Security Policy (CSP) | Package tiers | `django-csp>=4.0` (installé automatiquement) |
| Tasks Framework (tâches async) | Package tiers | `django-tasks>=0.5` (installé automatiquement) |

**Dépendances déclarées dans `pyproject.toml`** :

```toml
[project]
dependencies = [
    "django>=5.2,<6.0",
    "django-csp>=4.0",
    "django-tasks>=0.5",
]
```

**Évolution future** : quand Django intégrera nativement le CSP middleware et le Tasks Framework, la couche `mangoflow.compat` sera mise à jour pour utiliser les APIs natives et les packages tiers deviendront optionnels. Le code développeur ne changera pas — l'API MangoFlow reste identique.

**Tests CI** : la suite de tests MangoFlow tourne sur :
- Django 5.2 (LTS, cible principale)
- Branche `main` de Django (nightly, détection anticipée des breaking changes)

MangoFlow suit le calendrier de release Django avec un délai maximum de 2 semaines entre la sortie d'une nouvelle version Django et le support MangoFlow.

---

## 3. CLI et Expérience Développeur

### 3.1 Installation

```bash
pip install mangoflow
```

Prérequis : Python 3.12+, Node.js 20+ (pour Vite), pip ou uv.

### 3.2 Commandes principales

| Commande | Description | Options clés |
|---|---|---|
| `mango create <n>` | Crée un nouveau projet | `--template, --db, --css, --auth` |
| `mango dev` | Lance le serveur de développement | `--port, --host, --no-browser` |
| `mango build` | Build de production | `--analyze, --no-minify` |
| `mango deploy` | Déploie l'application | `--target (docker\|fly\|railway)` |
| `mango generate page <path>` | Génère une nouvelle page | `--layout, --guard` |
| `mango generate component <n>` | Génère un composant | `--props, --slots` |
| `mango generate model <n>` | Génère un modèle + migration | `--fields` |
| `mango generate action <n>` | Génère une action serveur | `--model, --auth` |
| `mango generate store <n>` | Génère un store | `--computed, --actions` |
| `mango db migrate` | Applique les migrations | Alias de `manage.py migrate` |
| `mango db makemigrations` | Crée les migrations | Alias de `manage.py makemigrations` |
| `mango db seed` | Charge les données initiales | `--file, --fixture` |
| `mango db shell` | Lance le shell DB | |
| `mango shell` | Shell Python interactif | IPython si disponible |
| `mango test` | Lance les tests | `--coverage, --e2e, --watch` |
| `mango lint` | Vérifie le code | Ruff + djhtml |
| `mango check` | Vérifie la configuration | System checks étendus |
| `mango routes` | Affiche toutes les routes | `--verbose, --json` |
| `mango migrate-project` | Migre un projet Django existant vers MangoFlow | `--full, --structure-only` |
| `mango refactor <type> <name>` | Renomme un modèle/champ dans tout le projet | `--rename, --dry-run` |
| `mango optimize` | Suggère les optimisations de relations (N+1) | `--fix, --watch` |
| `mango manage <cmd>` | Proxy vers manage.py | Accès direct Django |

### 3.3 Scaffolding interactif

La commande `mango create` lance un assistant interactif :

```
$ mango create myapp

┌  MangoFlow v1.0
│
◇  Nom du projet : myapp
│
◆  Base de données ?
│  ● SQLite (défaut, zéro config)
│  ○ PostgreSQL
│  ○ MySQL
│
◆  Framework CSS ?
│  ● Tailwind CSS
│  ○ Vanilla CSS
│  ○ Sass/SCSS
│
◆  Activer l'authentification ?
│  ● Oui (email + mot de passe)
│  ○ Oui (+ providers OAuth)
│  ○ Non
│
◆  Activer le temps réel (WebSocket) ?
│  ● Oui
│  ○ Non
│
└  Projet créé ! cd myapp && mango dev
```

### 3.4 Serveur de développement

La commande `mango dev` lance simultanément :

- Le serveur Django (runserver ou uvicorn selon la config)
- Le serveur Vite en mode dev (HMR pour JS/CSS/templates)
- Le watcher de fichiers pour le rechargement automatique des templates, composants, actions et routes
- L'error overlay dans le navigateur avec stack traces complètes (Python + Template)
- Le panneau DevTools intégré (inspecteur de composants, store, requêtes réseau, WebSocket)

---

## 4. Structure de Projet et Conventions

### 4.1 Arborescence standard

```
myapp/
├── app.config.py              # Configuration centrale
├── pages/                      # File-based routing
│   ├── __layout.html          # Layout racine
│   ├── __error.html           # Page d'erreur globale
│   ├── __loading.html         # État de chargement global
│   ├── index.html             # → /
│   ├── about.html             # → /about
│   ├── blog/
│   │   ├── __layout.html      # Layout blog
│   │   ├── __loading.html     # Loading blog
│   │   ├── index.html         # → /blog
│   │   └── [slug].html        # → /blog/<slug>
│   ├── dashboard/
│   │   ├── __guard.py         # Protection de route
│   │   ├── __layout.html
│   │   └── index.html         # → /dashboard
│   └── api/                    # Routes API
│       ├── users.py           # → /api/users
│       └── posts.py           # → /api/posts
├── components/                 # Composants réutilisables
│   ├── ui/                    # Composants UI génériques
│   │   ├── button.html
│   │   ├── card.html
│   │   ├── modal.html
│   │   └── dropdown.html
│   └── app/                   # Composants métier
│       ├── navbar.html
│       └── post_card.html
├── models/                     # Modèles Django
│   ├── __init__.py
│   ├── user.py
│   └── blog.py
├── actions/                    # Server actions
│   ├── auth.py
│   └── blog.py
├── stores/                     # State management
│   ├── auth.py
│   └── ui.py
├── middleware/                  # Middlewares custom
│   └── analytics.py
├── signals/                    # Signal handlers
│   └── blog.py
├── validators/                 # Validators custom
│   └── blog.py
├── management/                 # Commandes custom
│   └── commands/
│       └── seed_blog.py
├── fixtures/                   # Données initiales
│   └── initial_data.json
├── static/                     # Assets statiques
│   ├── css/
│   ├── js/                    # JS custom (optionnel)
│   ├── images/
│   └── fonts/
├── templates/                  # Templates globaux (emails, etc.)
│   └── emails/
│       └── welcome.html
├── locale/                     # Traductions
│   ├── fr/LC_MESSAGES/
│   └── en/LC_MESSAGES/
├── tests/                      # Tests
│   ├── test_models.py
│   ├── test_actions.py
│   └── e2e/
│       └── test_blog.py
├── migrations/                 # Migrations Django
└── media/                      # Uploads utilisateur
```

### 4.2 Fichiers spéciaux

| Fichier | Rôle | Emplacement |
|---|---|---|
| `__layout.html` | Layout enveloppant les pages enfants. Cascade automatique. | `pages/` et sous-dossiers |
| `__error.html` | Page d'erreur (404, 500). Hérite du layout parent. | `pages/` et sous-dossiers |
| `__loading.html` | Skeleton/loader affiché pendant le chargement SPA. | `pages/` et sous-dossiers |
| `__guard.py` | Protection de route : vérifie l'accès **avant** le rendu et bloque/redirige. | `pages/` et sous-dossiers |
| `__middleware.py` | Traitement de requête/réponse : modifie les headers, log, etc. **sans bloquer**. | `pages/` et sous-dossiers |
| `app.config.py` | Configuration centrale unique du projet. | racine du projet |

**Distinction `__guard.py` vs `__middleware.py`** :

Les deux s'appliquent automatiquement aux routes enfants, mais ont des rôles et des moments d'exécution distincts :

| Aspect | `__guard.py` | `__middleware.py` |
|---|---|---|
| **Rôle** | Contrôle d'accès (oui/non) | Traitement transversal (requête/réponse) |
| **Exécution** | **Avant** le rendu de la vue. Si le guard échoue, la vue n'est jamais exécutée | **Autour** de la vue (avant et après) |
| **Retour attendu** | `None` (accès accordé) ou `redirect()`/`HttpResponse` (accès refusé) | La réponse, éventuellement modifiée |
| **Cas d'usage** | Auth, rôles, permissions, abonnement, feature flags | Analytics, headers custom, timing, CORS, logging |
| **Equivalent Django** | `LoginRequiredMixin`, `PermissionRequiredMixin` | `Middleware` classique |

```python
# pages/dashboard/__guard.py — Bloque si non authentifié
@guard
def require_auth(request):
    if not request.user.is_authenticated:
        return redirect('/login', next=request.path)
    # Retourne None = accès accordé

# pages/dashboard/__middleware.py — Ne bloque pas, ajoute des headers
@middleware
def add_timing(request, response):
    response['X-Dashboard-Version'] = '2.0'
    return response
```

### 4.3 Modularité multi-domaines

L'arborescence standard (Section 4.1) convient aux projets de petite à moyenne taille. Pour les projets plus importants comportant plusieurs domaines métier, MangoFlow supporte une **organisation par domaine** via des sous-dossiers nomm��s dans chaque répertoire :

```
myapp/
├── app.config.py
├── pages/
│   ├── index.html
│   ├── blog/...
│   ├── shop/...
│   └── api/...
├── models/
│   ├── __init__.py
│   ├── blog/                    # Domaine blog
│   │   ├── __init__.py
│   │   ├── post.py
│   │   ├─��� comment.py
│   │   └── tag.py
│   ├── shop/                    # Domaine e-commerce
│   │   ├── __init__.py
│   │   ├── product.py
│   │   ├── order.py
│   │   └── payment.py
│   └── accounts/                # Domaine utilisateurs
│       ├── __init__.py
│       └── user.py
├── actions/
│   ├── blog/
│   │   ├── posts.py
│   │   └── comments.py
│   ├── shop/
│   │   ├── cart.py
│   │   └── checkout.py
│   └── accounts/
│       └── auth.py
├── stores/
│   ├── cart.py
│   └── auth.py
├── signals/
│   ├── blog.py
│   ��── shop.py
├── tests/
│   ├── blog/
│   │   ├── test_models.py
│   │   └── test_actions.py
│   └── shop/
│       ├── test_models.py
│       └── test_actions.py
└── migrations/
    ├── blog/                    # Migrations par domaine
    └── shop/
```

**Règles d'auto-découverte** : le framework scanne récursivement les dossiers `models/`, `actions/`, `stores/`, `signals/`, `middleware/`, `validators/`. Tout fichier Python contenant les décorateurs appropriés (`@action`, `@store`, etc.) est enregistré automatiquement, quelle que soit la profondeur d'imbrication.

**Migrations par domaine** : quand les modèles sont organisés par sous-dossiers, les migrations sont regroupées par domaine. Le framework configure automatiquement des `app_label` Django distincts si les sous-dossiers contiennent un fichier `apps.py` :

```python
# models/blog/apps.py (optionnel — active les migrations séparées)
from mangoflow import DomainConfig

class BlogConfig(DomainConfig):
    name = 'blog'
    verbose_name = 'Blog'
```

Sans `apps.py`, tous les modèles restent sous un seul `app_label` (le nom du projet) avec des migrations unifiées dans `migrations/`.

**Différence avec les apps Django** : cette organisation n'est **pas** un système d'apps Django séparées (pas de `INSTALLED_APPS` multiple). C'est une organisation de fichiers au sein d'une seule application Django, avec la possibilité d'opter pour des migrations séparées via `DomainConfig`. Ce choix évite la complexité des dépendances inter-apps de Django tout en offrant une structure claire pour les gros projets.

### 4.4 Coexistence avec Django classique

Pour l'adoption progressive et la migration de projets Django existants, MangoFlow peut coexister avec des vues et routes Django classiques :

#### 4.4.1 Routes Django classiques via `extra_urlpatterns`

```python
# app.config.py
from django.urls import path, include

config = Config(
    extra_urlpatterns=[
        path('legacy/', include('legacy_app.urls')),        # App Django existante
        path('old-api/', include('rest_framework.urls')),    # DRF existant
    ],
)
```

Les routes `extra_urlpatterns` sont enregistrées **après** les routes file-based. En cas de conflit, les routes file-based ont la priorité. Pour inverser, utiliser `extra_urlpatterns_priority='first'`.

#### 4.4.2 Vues Django classiques dans `pages/`

En plus des vues co-localisées (Section 8.3.6), un fichier `.py` dans `pages/` **sans** fichier `.html` correspondant est traité comme une vue Django classique :

```python
# pages/api/legacy_export.py
from django.http import JsonResponse

def view(request):
    """Vue Django pure — pas de template MangoFlow, pas de x-*, pas de layout."""
    data = generate_export(request.user)
    return JsonResponse(data)
```

Le framework détecte l'absence de template HTML et enregistre la fonction `view()` directement comme vue Django sans l'envelopper dans le système de layouts/fragments SPA.

#### 4.4.3 Guide de migration progressive

Un projet Django existant peut adopter MangoFlow de manière incrémentale :

1. **Installer MangoFlow** dans le projet existant (`pip install mangoflow`)
2. **Cr��er `app.config.py`** avec `extra_urlpatterns` pointant vers les `urls.py` existants
3. **Créer `pages/`** et y ajouter les nouvelles pages en MangoFlow
4. **Migrer progressivement** les vues existantes vers `pages/` au rythme souhaité
5. La commande `mango migrate-project` (assistant) analyse un projet Django existant et génère une structure MangoFlow initiale avec les `extra_urlpatterns` appropriés

---

## 5. Système de Configuration

### 5.1 Fichier app.config.py

MangoFlow utilise un fichier de configuration unique et typé, `app.config.py`, qui remplace le `settings.py` de Django. Le framework génère automatiquement le `settings.py` Django correspondant en interne.

```python
from mangoflow import Config

config = Config(
    name='myapp',
    debug=True,
    secret_key='auto',  # Généré auto en dev, variable d'env en prod

    # Base de données
    database=Config.Database(
        engine='postgresql',
        name='myapp_db',
        host='localhost',
        port=5432,
        # OU connection string : url='postgresql://user:pass@host/db'
    ),

    # Build
    build=Config.Build(
        css='tailwind',
        minify=True,
        code_splitting=True,
        prefetch='viewport',  # viewport | hover | none
        sourcemaps='hidden',  # true | false | hidden
    ),

    # Auth
    auth=Config.Auth(
        enabled=True,
        model='models.User',
        providers=['email', 'google', 'github'],
        session_engine='db',  # db | cache | jwt
        password_validators=['min_length:8', 'common', 'numeric', 'similar'],
        login_url='/login',
        login_redirect='/dashboard',
    ),

    # Cache
    cache=Config.Cache(
        backend='redis',  # memory | redis | memcached | db
        url='redis://localhost:6379/0',
        timeout=300,
    ),

    # Email
    email=Config.Email(
        backend='smtp',  # smtp | console | file | memory
        host='smtp.example.com',
        port=587,
        use_tls=True,
    ),

    # Temps réel
    realtime=Config.Realtime(
        enabled=True,
        engine='redis',  # memory | redis
        url='redis://localhost:6379/1',
    ),

    # i18n
    i18n=Config.I18n(
        default_language='fr',
        languages=['fr', 'en', 'wo'],  # Wolof support
        timezone='Africa/Dakar',
        use_i18n=True,
        use_l10n=True,
        use_tz=True,
    ),

    # Sécurité
    security=Config.Security(
        csrf=True,
        cors_origins=['https://myapp.com'],
        csp=Config.CSP(
            default_src=["'self'"],
            script_src=["'self'", "'nonce'"],
        ),
        allowed_hosts=['*'],
        ssl_redirect=False,  # True en production
    ),

    # Fichiers statiques
    static=Config.Static(
        url='/static/',
        cdn=None,  # URL CDN en production
    ),

    # Media (uploads)
    media=Config.Media(
        url='/media/',
        storage='local',  # local | s3 | gcs | azure
        max_upload_size='10MB',
    ),

    # Logging
    logging=Config.Logging(
        level='DEBUG',  # DEBUG | INFO | WARNING | ERROR
        format='rich',  # rich | json | simple
    ),

    # Déploiement
    deploy=Config.Deploy(
        target='docker',  # docker | fly | railway | render
        workers=4,
        static_cdn=True,
    ),
)
```

### 5.2 Variables d'environnement

MangoFlow charge automatiquement un fichier `.env` à la racine du projet. Toute valeur dans `app.config.py` peut être surchargée par une variable d'environnement préfixée `MANGO_` :

```bash
# .env
MANGO_DEBUG=false
MANGO_DATABASE_URL=postgresql://user:pass@db:5432/prod
MANGO_SECRET_KEY=super-secret-key-here
MANGO_CACHE_URL=redis://redis:6379/0
MANGO_EMAIL_HOST_PASSWORD=smtp-password
```

### 5.3 Accès à la configuration Django brute

Pour les cas avancés, le développeur peut accéder et étendre la configuration Django générée :

```python
# app.config.py
config = Config(
    # ... config MangoFlow ...
    django_settings={
        'INSTALLED_APPS_EXTRA': ['django_extensions', 'debug_toolbar'],
        'DATA_UPLOAD_MAX_MEMORY_SIZE': 10485760,
        # Toute clé Django valide
    },
)
```

---

## 6. Couche Modèle (ORM)

### 6.1 Philosophie

MangoFlow utilise l'ORM Django tel quel, sans modification ni surcouche. C'est un choix délibéré : l'ORM Django est mature, puissant et bien documenté. Les modèles sont définis dans le dossier `models/` et auto-découverts par le framework.

### 6.2 Définition des modèles

```python
# models/blog.py
from django.db import models
from django.utils.text import slugify

class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    excerpt = models.TextField(max_length=500, blank=True)
    cover_image = models.ImageField(upload_to='posts/covers/', blank=True)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey('User', on_delete=models.CASCADE, related_name='posts')
    tags = models.ManyToManyField('Tag', blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['-created_at', 'published'])]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
```

### 6.3 Fonctionnalités ORM supportées

100% de l'ORM Django est disponible sans restriction :

- **Types de champs** : tous les champs Django (CharField, TextField, IntegerField, JSONField, ArrayField, etc.)
- **Relations** : ForeignKey, OneToOneField, ManyToManyField, GenericForeignKey
- **QuerySets** : filter, exclude, annotate, aggregate, select_related, prefetch_related, values, etc.
- **Managers** : managers custom, QuerySet.as_manager()
- **Migrations** : makemigrations, migrate, squashmigrations, RunPython, RunSQL
- **Transactions** : atomic, on_commit, select_for_update, savepoint
- **Raw SQL** : raw(), connection.cursor(), extra()
- **Agrégation** : Sum, Count, Avg, Min, Max, F(), Q(), Subquery, OuterRef
- **Recherche full-text** : SearchVector, SearchQuery, TrigramSimilarity (PostgreSQL)
- **Expressions conditionnelles** : Case, When, Value
- **Fonctions de base de données** : Coalesce, Cast, Now, ExtractYear, etc.
- **Bases multiples** : DATABASE_ROUTERS, using(), allow_migrate
- **Lookups custom** : RegisterLookup pour des filtres personnalisés
- **Optimisation** : only(), defer(), iterator(), chunk

### 6.4 Auto-découverte des modèles

Tous les fichiers dans `models/` sont automatiquement importés. Le `__init__.py` est généré automatiquement pour exporter tous les modèles. Les migrations sont stockées dans `migrations/` à la racine du projet.

### 6.5 Bases de données supportées

| Base de données | Support | Notes |
|---|---|---|
| SQLite | Complet | Défaut en développement |
| PostgreSQL | Complet + extensions | Recommandé en production (full-text, JSONB, ArrayField) |
| MySQL / MariaDB | Complet | MariaDB 10.6+ |
| Oracle | Complet | Via Django Oracle backend |

### 6.6 Données initiales et fixtures

MangoFlow supporte les fixtures Django (JSON, YAML, XML) via le dossier `fixtures/` et la commande `mango db seed`. Les fixtures sont chargées automatiquement après la première migration si un fichier `initial_data` existe.

---

## 7. Système de Routage

### 7.1 File-based routing

Le routage est entièrement basé sur la structure de fichiers dans le dossier `pages/`. Le framework scanne ce dossier au démarrage et génère les URL patterns Django automatiquement.

| Fichier | URL | Pattern Django généré |
|---|---|---|
| `pages/index.html` | `/` | `path('', view)` |
| `pages/about.html` | `/about` | `path('about/', view)` |
| `pages/blog/index.html` | `/blog` | `path('blog/', view)` |
| `pages/blog/[slug].html` | `/blog/<slug>` | `path('blog/<slug:slug>/', view)` |
| `pages/blog/[id].html` | `/blog/<id>` | `path('blog/<int:id>/', view)` |
| `pages/docs/[...path].html` | `/docs/<path>` | `path('docs/<path:path>/', view)` |
| `pages/api/users.py` | `/api/users` | `path('api/users/', api_view)` |
| `pages/(auth)/login.html` | `/login` | Route groupée (partage layout sans préfixe URL) |

### 7.2 Paramètres de route typés

Les crochets dans les noms de fichiers définissent des paramètres dynamiques. Le type est inféré automatiquement ou spécifié explicitement :

- `[slug]` → `<slug:slug>` (alphanumérique + tirets)
- `[id]` → `<int:id>` (entier)
- `[uuid]` → `<uuid:uuid>` (UUID)
- `[...path]` → `<path:path>` (catch-all, segments multiples)
- `[username:str]` → `<str:username>` (type explicite)

#### 7.2.1 Résolution des conflits de routes

Quand plusieurs fichiers peuvent correspondre à la même URL, le `FileRouter` applique un **ordre de priorité strict** et détecte les conflits à la compilation :

**Ordre de priorité (du plus spécifique au plus générique)** :

1. **Routes statiques** : `blog/featured.html` (chemin exact)
2. **Paramètres typés spécifiques** : `blog/[id].html` (`<int:id>` — ne matche que des entiers)
3. **Paramètres typés génériques** : `blog/[slug].html` (`<slug:slug>` — alphanumérique + tirets)
4. **Paramètres string** : `blog/[name:str].html` (`<str:name>` — tout sauf `/`)
5. **Catch-all** : `blog/[...path].html` (`<path:path>` — tout y compris `/`)

**Cas concrets** :

| URL | `blog/featured.html` | `blog/[id].html` | `blog/[slug].html` | Résolution |
|---|---|---|---|---|
| `/blog/featured` | Match | Non (pas un int) | Match | → `featured.html` (priorité statique) |
| `/blog/42` | Non | Match | Match | → `[id].html` (int plus spécifique que slug) |
| `/blog/mon-article` | Non | Non (pas un int) | Match | → `[slug].html` |

**Doublons détectés** : si `pages/about.html` et `pages/about/index.html` existent tous les deux, le compilateur émet une **erreur** à la compilation (`mango check`) :

```
ERROR: Route conflict detected:
  pages/about.html          → /about
  pages/about/index.html    → /about
  Both resolve to the same URL. Remove one of them.
```

**Conflits ambigus** : si deux paramètres du même type existent dans le même dossier (ex : `blog/[slug].html` et `blog/[title].html`), c'est également une erreur de compilation car les deux routes sont indistinguables.

La commande `mango routes` affiche l'ordre de résolution et signale les conflits potentiels.

### 7.3 Layouts imbriqués

Les fichiers `__layout.html` créent des layouts qui enveloppent automatiquement toutes les pages enfants. Ils cascadent : un layout enfant hérite du layout parent.

```html
<!-- pages/__layout.html (layout racine) -->
<html lang="{{ LANGUAGE_CODE }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}{{ page_title|default:'MonApp' }}{% endblock %}</title>
    {% framework_head %}
</head>
<body>
    {% component 'navbar' %}
    <main>
        {% page %}  {# Le contenu de la page s'insère ici #}
    </main>
    {% component 'footer' %}
    {% framework_scripts %}
</body>
</html>
```

### 7.4 Guards (Protection de routes)

```python
# pages/dashboard/__guard.py
from mangoflow import guard, redirect

@guard
def require_auth(request):
    if not request.user.is_authenticated:
        return redirect('/login', next=request.path)

@guard
def require_role(request, role='admin'):
    if request.user.role != role:
        return redirect('/403')
```

### 7.5 Routes API

Les fichiers Python dans `pages/api/` deviennent automatiquement des endpoints REST :

```python
# pages/api/posts.py
from mangoflow import api

@api.get
def list_posts(request, page: int = 1, search: str = ''):
    posts = Post.objects.filter(published=True)
    if search:
        posts = posts.filter(title__icontains=search)
    return api.paginate(posts, page=page, per_page=20)

@api.post(auth_required=True)
def create_post(request, title: str, content: str):
    post = Post.objects.create(author=request.user, title=title, content=content)
    return {'id': post.id, 'slug': post.slug}, 201

@api.put(auth_required=True)
def update_post(request, id: int, title: str = None, content: str = None):
    post = get_object_or_404(Post, id=id, author=request.user)
    if title: post.title = title
    if content: post.content = content
    post.save()
    return {'updated': True}

@api.delete(auth_required=True)
def delete_post(request, id: int):
    Post.objects.filter(id=id, author=request.user).delete()
    return {'deleted': True}
```

#### 7.5.1 Versioning d'API

MangoFlow supporte le versioning des routes API via des sous-dossiers dans `pages/api/` :

```
pages/
  api/
    v1/
      posts.py           # → /api/v1/posts
      users.py           # → /api/v1/users
    v2/
      posts.py           # → /api/v2/posts (nouvelle version)
      users.py           # → /api/v2/users
```

**Versioning par header** (alternative au versioning par URL) :

```python
# app.config.py
config = Config(
    api=Config.API(
        versioning='header',  # url (défaut) | header | query
        default_version='v1',
        header_name='X-API-Version',  # Pour versioning='header'
    ),
)
```

Avec `versioning='header'`, les fichiers API restent dans `pages/api/` sans sous-dossier de version. Le framework route vers la bonne version selon le header :

```python
# pages/api/posts.py
from mangoflow import api

@api.get(version='v1')
def list_posts_v1(request):
    return api.paginate(Post.objects.filter(published=True))

@api.get(version='v2')
def list_posts_v2(request):
    # V2 ajoute le champ author et un format différent
    return api.paginate(Post.objects.filter(published=True).select_related('author'))
```

**Dépréciation** : une version peut être marquée comme dépréciée, ce qui ajoute un header `Deprecation` dans les réponses :

```python
@api.get(version='v1', deprecated=True, sunset='2026-12-01')
def list_posts_v1(request):
    ...
```

#### 7.5.2 Documentation OpenAPI automatique

Le framework génère automatiquement une spécification **OpenAPI 3.1** à partir des routes API et de leurs type hints Python :

```python
# app.config.py
config = Config(
    api=Config.API(
        docs=True,             # Active la documentation (défaut: True en dev, False en prod)
        docs_url='/api/docs',  # URL de l'interface Swagger UI
        schema_url='/api/schema.json',  # URL du schéma OpenAPI brut
        title='MonApp API',
        version='1.0.0',
    ),
)
```

**Génération du schéma** : les informations sont extraites de :

| Source | Information extraite |
|---|---|
| Type hints des paramètres (`title: str`, `page: int = 1`) | Types, paramètres obligatoires/optionnels, valeurs par défaut |
| Décorateurs (`@api.get`, `@api.post`) | Méthodes HTTP |
| Docstrings des fonctions | Description de l'endpoint |
| `auth_required`, `permissions` | Schémas de sécurité |
| `rate_limit` | Header `X-RateLimit-*` documenté |
| Modèle retourné | Schéma de réponse (inféré depuis la classe `Serialization` du modèle) |

```python
@api.get
def list_posts(request, page: int = 1, search: str = '', category: Literal['tech', 'life', 'news'] = None):
    """
    Liste les articles publiés.

    Retourne une liste paginée d'articles avec filtrage optionnel
    par recherche textuelle et catégorie.
    """
    ...
```

Génère automatiquement le schéma OpenAPI avec les paramètres query, les types, les enums, et la description.

**Interface de documentation** : accessible à `/api/docs` en développement, affiche une interface Swagger UI interactive permettant de tester les endpoints directement.

#### 7.5.3 Content negotiation

Les routes API supportent la négociation de contenu via le header `Accept` :

```python
@api.get(formats=['json', 'csv', 'xml'])
def export_posts(request):
    posts = Post.objects.filter(published=True)
    return posts  # Le format est choisi selon le header Accept
```

| Header `Accept` | Format de réponse | Content-Type |
|---|---|---|
| `application/json` (défaut) | JSON | `application/json` |
| `text/csv` | CSV | `text/csv` |
| `application/xml` | XML | `application/xml` |
| `application/msgpack` | MessagePack (si installé) | `application/msgpack` |

Le format peut aussi être forcé via un paramètre query : `/api/posts?format=csv`.

**Sérialiseurs custom par format** :

```python
@api.get(formats=['json', 'csv'])
def export_posts(request):
    posts = Post.objects.filter(published=True)
    return api.respond(posts, csv_fields=['title', 'author__name', 'created_at'])
```

#### 7.5.4 Distinction routes API vs server actions

| Critère | Routes API (`pages/api/`) | Server Actions (`actions/`) |
|---|---|---|
| **Usage principal** | API publique, intégrations tierces, apps mobiles | Interactivité UI, formulaires, logique métier interne |
| **Format** | JSON (+ CSV, XML, etc.) | JSON + fragments HTML + redirections + toasts |
| **Appel** | `fetch('/api/...')`, clients REST, apps mobiles | Attributs `x-action`, formulaires `{% form %}` |
| **Documentation** | OpenAPI auto-générée | Non documentée publiquement |
| **Versioning** | Oui (URL, header, query) | Non (couplé à l'UI) |
| **CSRF** | Désactivé (auth par token/JWT) | Activé (session + cookie) |
| **Cache** | Cache HTTP (`Cache-Control`, `ETag`) | Pas de cache HTTP (données fraîches) |

#### 7.5.5 Support GraphQL

MangoFlow ne fournit pas de couche GraphQL intégrée nativement. Le support GraphQL est disponible via le plugin `mangoflow-graphql` ou via l'intégration de librairies Django tierces :

```python
# app.config.py — via plugin MangoFlow
config = Config(
    plugins=['mangoflow-graphql'],
)

# OU via une app Django tierce (Strawberry, Graphene)
config = Config(
    django_settings={
        'INSTALLED_APPS_EXTRA': ['strawberry.django'],
    },
    extra_urlpatterns=[
        path('graphql/', strawberry_view),
    ],
)
```

### 7.6 Routes groupées

Les dossiers entre parenthèses créent des groupes de routes qui partagent un layout sans ajouter de préfixe à l'URL :

```
pages/
  (auth)/
    __layout.html     # Layout partagé login/register (pas de navbar)
    login.html        # → /login (pas /auth/login)
    register.html     # → /register
    forgot.html       # → /forgot
```

### 7.7 Noms de routes et `reverse()`

Le `FileRouter` génère automatiquement un **nom de route Django** pour chaque page, dérivé du chemin du fichier :

| Fichier | URL | Nom de route généré |
|---|---|---|
| `pages/index.html` | `/` | `index` |
| `pages/about.html` | `/about` | `about` |
| `pages/blog/index.html` | `/blog` | `blog:index` |
| `pages/blog/[slug].html` | `/blog/<slug>` | `blog:detail` |
| `pages/blog/[id].html` | `/blog/<id>` | `blog:detail_by_id` |
| `pages/dashboard/settings.html` | `/dashboard/settings` | `dashboard:settings` |
| `pages/api/users.py` | `/api/users` | `api:users` |
| `pages/(auth)/login.html` | `/login` | `auth:login` |

**Convention de nommage** :
- Les sous-dossiers deviennent des **namespaces** séparés par `:`
- `index.html` → nom `index` dans le namespace du dossier parent
- `[param].html` → nom `detail` (un seul paramètre) ou `detail_by_<param>` (si ambiguïté)
- `[...path].html` → nom `catch_all`
- Les groupes `(nom)/` utilisent le nom du groupe comme namespace

**Utilisation dans le code Python** :

```python
from django.urls import reverse

reverse('blog:detail', kwargs={'slug': 'mon-article'})  # → /blog/mon-article
reverse('index')  # → /
reverse('dashboard:settings')  # → /dashboard/settings
```

**Utilisation dans les templates** :

```django
<a href="{% url 'blog:detail' slug=post.slug %}">{{ post.title }}</a>
<a href="{% url 'index' %}">Accueil</a>
```

**Override du nom** : pour personnaliser le nom d'une route, ajouter un commentaire spécial en première ligne du template :

```html
{# @route name=blog-post #}
{% query 'post' from='blog.Post' get='slug=url.slug' %}
<h1>{{ post.title }}</h1>
```

**Commande `mango routes`** : affiche toutes les routes avec leurs noms, URLs, paramètres, guards et layouts :

```bash
$ mango routes
┌─────────────────────┬──────────────────────┬─────────────┬────────────┐
│ Nom                 │ URL                  │ Params      │ Guard      │
├─────────────────────┼──────────────────────┼─────────────┼────────────┤
│ index               │ /                    │             │            │
│ about               │ /about               │             │            │
│ blog:index          │ /blog                │             │            │
│ blog:detail         │ /blog/<slug>         │ slug:str    │            │
│ dashboard:index     │ /dashboard           │             │ require_auth│
│ api:users           │ /api/users           │             │            │
└─────────────────────┴──────────────────────┴─────────────┴────────────┘
```

#### 7.7.1 Type-safe routing

Next.js ne fournit aucune type-safety sur les routes : un lien vers `/blogg/my-post` (typo) ne sera détecté qu'au runtime. MangoFlow résout ce problème avec des **helpers de routes typés** générés automatiquement.

**Génération automatique** : au démarrage du serveur (et à chaque modification en dev), le framework génère un module Python `mangoflow.routes` avec des fonctions helper pour chaque route :

```python
# mangoflow/routes.py (généré automatiquement — ne pas modifier)
from django.urls import reverse

def index() -> str:
    return reverse('index')

def about() -> str:
    return reverse('about')

def blog_index() -> str:
    return reverse('blog:index')

def blog_detail(*, slug: str) -> str:
    return reverse('blog:detail', kwargs={'slug': slug})

def dashboard_index() -> str:
    return reverse('dashboard:index')

def api_users() -> str:
    return reverse('api:users')
```

**Utilisation dans le code Python** :

```python
from mangoflow.routes import blog_detail, dashboard_index

@action
def create_post(request, title: str, content: str):
    post = Post.objects.create(author=request.user, title=title, content=content)
    return redirect(blog_detail(slug=post.slug))  # ✅ Typé — erreur IDE si le param manque
    # return redirect(f'/blog/{post.slug}')        # ❌ Non typé — typo silencieuse
```

**Utilisation dans les templates** :

```django
{# Helper template tag — vérifié à la compilation #}
<a href="{% route 'blog:detail' slug=post.slug %}">{{ post.title }}</a>

{# Erreur à la compilation si la route n'existe pas #}
<a href="{% route 'blogg:detail' slug=post.slug %}">Typo !</a>
{# ERROR: Route 'blogg:detail' does not exist. Did you mean 'blog:detail'? #}
```

**Génération TypeScript** (pour les développeurs JS custom) :

Le fichier `mangoflow.d.ts` (Section 37.4) inclut aussi les helpers de routes typés :

```typescript
declare namespace MangoFlow.Routes {
    function index(): string;
    function blog_detail(params: { slug: string }): string;
    function dashboard_index(): string;
}
```

**Vérification à la compilation** : la commande `mango check` vérifie que tous les liens dans les templates (`{% route %}`, `{% url %}`, `href`) pointent vers des routes existantes avec les bons paramètres. Les liens cassés sont détectés **avant le déploiement**, pas au runtime.

### 7.8 Accès au routeur Django brut

Pour les cas avancés, le développeur peut ajouter des routes Django classiques via `app.config.py` :

```python
config = Config(
    extra_urlpatterns=[
        path('legacy/', include('legacy_app.urls')),
        re_path(r'^old/(?P<pk>[0-9]+)/$', legacy_view),
    ],
)
```

### 7.9 Génération de pages statiques (SSG / ISR)

Pour les pages dont le contenu change rarement (blog, documentation, pages marketing), MangoFlow supporte la **génération statique** à la compilation et la **regénération incrémentale** en production.

#### 7.9.1 Static Site Generation (SSG)

Une page est marquée comme statique via un commentaire directive :

```html
{# @static #}
{% query 'posts' from='blog.Post' filter='published=True' %}
<h1>Blog</h1>
{% for post in posts %}
    <article>{{ post.title }}</article>
{% endfor %}
```

**Comportement** :
- À la compilation (`mango build`), le framework rend la page en HTML statique et la place dans `dist/`
- En production, le fichier HTML statique est servi directement (Nginx, CDN) sans passer par Django
- La page n'est pas re-rendue à chaque requête — le contenu est figé au moment du build

**Pages statiques avec paramètres dynamiques** : pour les pages comme `blog/[slug].html`, le développeur doit fournir la liste des chemins à générer :

```python
# pages/blog/[slug].py
from mangoflow import page_context, static_paths

@static_paths
def get_paths():
    """Retourne tous les slugs à pré-générer."""
    return [{'slug': post.slug} for post in Post.objects.filter(published=True)]

@page_context
def context(request, slug: str):
    return {'post': Post.objects.get(slug=slug)}
```

#### 7.9.2 Incremental Static Regeneration (ISR)

L'ISR permet de régénérer une page statique **en arrière-plan** après un délai configurable, sans rebuilder tout le site :

```html
{# @static revalidate=3600 #}  {# Régénère toutes les heures #}
{% query 'posts' from='blog.Post' filter='published=True' %}
```

**Comportement** :
1. La première requête sert la page statique en cache
2. Si le cache a expiré (`revalidate` secondes), la requête est servie immédiatement (stale) et une regénération est déclenchée en arrière-plan
3. Les requêtes suivantes reçoivent la page fraîchement générée

**Invalidation manuelle** : la regénération peut être déclenchée programmatiquement (par exemple après la publication d'un article) :

```python
from mangoflow.static import invalidate_page

@action
def publish_post(request, post_id: int):
    post = Post.objects.get(id=post_id)
    post.published = True
    post.save()
    invalidate_page('blog:index')  # Régénère la page blog index
    invalidate_page('blog:detail', slug=post.slug)  # Régénère la page de l'article
```

#### 7.9.3 Modes de rendu par page

| Directive | Mode | Quand utiliser |
|---|---|---|
| *(aucune)* | **SSR** (défaut) | Pages dynamiques, contenu personnalisé par utilisateur |
| `{# @static #}` | **SSG** | Pages identiques pour tous les visiteurs, contenu rarement modifié |
| `{# @static revalidate=N #}` | **ISR** | Pages à contenu semi-dynamique (actualités, catalogue) |

---

## 8. Couche Template et Composants

### 8.1 Moteur de templates

MangoFlow étend le moteur de templates Django avec des template tags et filtres custom. Toute la syntaxe Django existante reste valide : `{% if %}`, `{% for %}`, `{% block %}`, `{% include %}`, `{{ variable }}`, `{{ variable|filter }}`, etc.

### 8.2 Tags custom MangoFlow

| Tag | Description | Exemple |
|---|---|---|
| `{% framework_head %}` | Injecte CSS + meta SPA dans `<head>` | Requis dans le layout racine |
| `{% framework_scripts %}` | Injecte le runtime JS | Requis avant `</body>` |
| `{% page %}` | Point d'insertion de la page enfant dans un layout | Remplace `{% block content %}` |
| `{% component 'name' %}` | Insère un composant | `{% component 'card' title='Hello' %}` |
| `{% query 'var' from='Model' %}` | Data fetching déclaratif | `{% query 'posts' from='blog.Post' %}` |
| `{% fetch 'var' from='action' %}` | Appel d'action au rendu | `{% fetch 'stats' from='dashboard.get_stats' %}` |
| `{% live_query 'var' %}` | Query temps réel (WebSocket) | `{% live_query 'notifs' from='Notification' %}` |
| `{% form 'action' %}` | Formulaire lié à une action | `{% form 'auth.login' method='post' %}` |
| `{% paginate var %}` | Pagination automatique | `{% paginate posts per_page=10 %}` |
| `{% seo %}` | Balises meta SEO | `{% seo title='Blog' description='...' %}` |

### 8.3 Data fetching déclaratif

Les directives `{% query %}` permettent de charger des données directement dans les templates sans ��crire de vues Python :

```django
{% query 'posts' from='blog.Post' filter='published=True' order='-created_at' limit=10 %}
{% query 'post' from='blog.Post' get='slug=url.slug' %}
{% query 'comments' from='blog.Comment' filter='post=post' select_related='author' %}
{% query 'popular' from='blog.Post' annotate='like_count=Count(likes)' order='-like_count' limit=5 %}
```

Le framework compile ces directives en vues Django optimisées avec `select_related`/`prefetch_related` automatiques et caching.

#### 8.3.1 Pipeline de compilation des `{% query %}`

Le `TemplateCompiler` transforme chaque directive `{% query %}` en code ORM Django exécuté dans une vue générée automatiquement. Le pipeline se décompose en 4 étapes :

**Étape 1 — Parsing** : Au démarrage du serveur (et à chaque modification en dev), le compilateur scanne les templates des pages et extrait les nœuds `{% query %}` en un AST (Abstract Syntax Tree) intermédiaire. Chaque nœud contient : le nom de variable cible, le modèle source, et les paramètres (filter, order, limit, annotate, select_related, prefetch_related, get, cache).

**Étape 2 — Validation** : Le compilateur vérifie à la compilation :
- Que le modèle référencé existe dans le registre des modèles Django (`apps.get_model()`)
- Que les champs utilisés dans `filter`, `order`, `annotate` existent sur le modèle
- Que les lookups utilisés sont autorisés (voir 8.3.4 — Restrictions de sécurité)
- Que les relations dans `select_related`/`prefetch_related` sont valides

**Étape 3 — Génération de la vue** : Pour chaque page, le compilateur génère une fonction view Django interne qui :
1. Exécute les guards de la route
2. Construit les QuerySets à partir des nœuds `{% query %}` parsés
3. Injecte les résultats dans le contexte du template
4. Rend le template avec le contexte enrichi

```python
# Vue générée en interne (non modifiable par le développeur)
def _page_blog_index(request, **url_params):
    context = {'url': url_params, 'request': request}
    # Généré depuis {% query 'posts' from='blog.Post' filter='published=True' order='-created_at' limit=10 %}
    context['posts'] = Post.objects.filter(published=True).order_by('-created_at')[:10]
    # select_related/prefetch_related injectés par l'analyseur (étape 4)
    return render(request, 'pages/blog/index.html', context)
```

**Étape 4 — Optimisation automatique des relations (approche additive)** :

Le compilateur effectue une analyse statique **prudente et additive** pour détecter les accès aux relations et ajouter automatiquement les `select_related`/`prefetch_related` appropriés. L'approche est conçue pour être **sûre par défaut** : une optimisation manquée cause un N+1 (détectable au runtime), jamais un comportement incorrect.

**Niveaux de détection (implémentés progressivement)** :

| Niveau | Portée | Fiabilité | Phase |
|---|---|---|---|
| **L1 — Accès directs** | `{{ post.author.name }}` dans le même template | ~100% fiable | Phase 1 |
| **L2 — Boucles** | `{% for post in posts %}{{ post.author }}{% endfor %}` | ~100% fiable | Phase 1 |
| **L3 — Conditionnels** | `{% if post.author %}` (inclus par prudence) | ~95% fiable | Phase 2 |
| **L4 — Composants (1 niveau)** | Props passées à un composant enfant direct | ~90% fiable | Phase 3 |

**Ce qui n'est PAS détecté automatiquement** (par choix de sécurité) :
- Les accès via des filtres custom ou des méthodes de modèle (impossible sans exécution)
- Les accès à travers des composants imbriqués à plus d'un niveau de profondeur (trop de faux positifs)
- Les accès conditionnels complexes (`{% if condition %}{{ post.author }}{% endif %}` où `condition` est évaluée au runtime)

**Filet de sécurité : détection N+1 au runtime** :

Le monitoring intégré (Section 23.4) détecte automatiquement les N+1 queries au runtime et émet un warning :

```
[MangoFlow:Perf] ⚠ N+1 detected in pages/blog/index.html:
  {% query 'posts' from='blog.Post' %} executes 1 + 10 queries
  → post.author accessed 10 times without select_related
  Fix: add select_related='author' to the {% query %} tag
  Or: mango optimize --fix (applies automatically)
```

**Commande `mango optimize`** : analyse le projet au runtime (en dev) et suggère les optimisations de relations :

```bash
mango optimize                # Affiche les suggestions
mango optimize --fix          # Applique les select_related/prefetch_related manquants
mango optimize --watch        # Mode continu (suggère en temps réel pendant le dev)
```

**Override manuel** (toujours disponible et prioritaire) :

```django
{# Spécifier manuellement les relations #}
{% query 'posts' from='blog.Post' select_related='author,author__profile' prefetch_related='tags,comments' %}

{# Désactiver l'auto-détection pour cette query #}
{% query 'posts' from='blog.Post' auto_relations=False select_related='author' %}
```

**Principe** : l'analyse statique est un **bonus d'optimisation**, pas une promesse de couverture totale. Le vrai filet de sécurité est le monitoring N+1 au runtime + la commande `mango optimize`.

#### 8.3.2 Grammaire du langage d'expression

Les attributs `filter`, `annotate`, `order` et `get` des tags `{% query %}` utilisent un langage d'expression simplifié traduit en appels ORM Django. Ce n'est **pas** du Python arbitraire.

**Syntaxe des filtres (`filter=`)** :

```
filter_expr    := condition (',' condition)*
condition      := field_lookup '=' value
field_lookup   := field_name ('__' lookup_type)?
field_name     := identifier ('__' identifier)*    # Supporte les relations : author__name
lookup_type    := 'exact' | 'iexact' | 'contains' | 'icontains' | 'gt' | 'gte'
                | 'lt' | 'lte' | 'in' | 'startswith' | 'istartswith'
                | 'endswith' | 'iendswith' | 'range' | 'isnull' | 'date'
                | 'year' | 'month' | 'day' | 'regex' | 'iregex'
value          := literal | context_ref | url_ref
literal        := string | number | boolean | 'None'
context_ref    := identifier                       # Référence à une variable du contexte template
url_ref        := 'url.' identifier                # Référence à un paramètre d'URL
```

**Exemples et traduction ORM** :

| Expression `{% query %}` | Code ORM généré |
|---|---|
| `filter='published=True'` | `.filter(published=True)` |
| `filter='title__icontains=search'` | `.filter(title__icontains=search)` — `search` vient du contexte |
| `filter='author=request.user'` | `.filter(author=request.user)` |
| `filter='slug=url.slug'` | `.filter(slug=url_params['slug'])` |
| `filter='created_at__year=2026,published=True'` | `.filter(created_at__year=2026, published=True)` |
| `get='slug=url.slug'` | `.get(slug=url_params['slug'])` |

**Syntaxe des annotations (`annotate=`)** :

```
annotate_expr  := annotation (',' annotation)*
annotation     := identifier '=' agg_func '(' field_ref ')'
agg_func       := 'Count' | 'Sum' | 'Avg' | 'Min' | 'Max' | 'F'
field_ref      := field_name | string_literal
```

**Filtres complexes (Q objects)** :

Pour les filtres nécessitant des opérateurs OR ou des négations, la syntaxe inline ne suffit pas. Le développeur doit utiliser `{% fetch %}` avec une action Python ou une vue co-localisée (voir section 8.3.6) :

```django
{# Filtres simples : syntaxe inline suffisante #}
{% query 'posts' from='blog.Post' filter='published=True,author=request.user' %}

{# Filtres complexes (OR, NOT, sous-requêtes) : utiliser une action #}
{% fetch 'posts' from='blog.get_complex_posts' %}
```

```python
# actions/blog.py
@action
def get_complex_posts(request):
    return Post.objects.filter(
        Q(published=True) | Q(author=request.user)
    ).exclude(
        flagged=True
    ).annotate(
        score=F('likes') * 2 + F('comments_count')
    )
```

#### 8.3.3 Résolution des valeurs dynamiques

Les valeurs dans les expressions de filtre peuvent référencer plusieurs sources. L'ordre de résolution est :

1. **Littéraux** : `True`, `False`, `None`, nombres (`42`, `3.14`), chaînes entre guillemets (`'hello'`)
2. **Paramètres d'URL** (`url.xxx`) : `url.slug`, `url.id` — extraits des paramètres de route
3. **Requête** (`request.xxx`) : `request.user`, `request.user.id` — accès limité à `request.user` et `request.GET`
4. **Contexte template** : toute variable déjà définie par un `{% query %}` précédent dans le même template

**Validation des paramètres d'URL** : les valeurs `url.*` sont automatiquement typées selon la définition de la route (voir Section 7.2). Un `url.id` provenant d'une route `[id].html` est casté en `int`. Si le cast échoue, une erreur 404 est renvoyée.

**Sanitisation** : les valeurs provenant de `request.GET` sont échappées et ne peuvent pas contenir de lookups ORM (pas de `__` dans les valeurs). Toute tentative d'injection de lookup est rejetée avec une erreur 400.

#### 8.3.4 Restrictions de sécurité

Pour prévenir l'exposition accidentelle de données sensibles, le système `{% query %}` applique les règles suivantes :

**Modèles accessibles** : par défaut, tous les modèles du projet sont accessibles via `{% query %}`. Pour restreindre :

```python
# app.config.py
config = Config(
    templates=Config.Templates(
        query_allowed_models=['blog.Post', 'blog.Tag', 'blog.Comment'],  # Whitelist explicite
        # OU
        query_blocked_models=['auth.User'],  # Blacklist (tous sauf ceux-ci)
    ),
)
```

**Champs interdits** : les champs suivants ne sont **jamais** accessibles via `{% query %}` dans les templates :
- `password`, `password_hash` et tout champ contenant `password` ou `secret` dans le nom
- Les champs listés dans `Meta.query_hidden_fields` du modèle

```python
class User(AbstractUser):
    class Meta:
        query_hidden_fields = ['password', 'email', 'last_login', 'api_token']
```

**Lookups interdits** : les lookups suivants sont bloqués par défaut sur les champs sensibles pour empêcher l'exfiltration de données caractère par caractère :
- `startswith`, `istartswith`, `endswith`, `iendswith`, `regex`, `iregex` sur les champs marqués sensibles
- `contains`, `icontains` sur les champs `password`, `token`, `secret`

**Vérification à la compilation** : le compilateur émet une erreur si un `{% query %}` tente d'accéder à un modèle ou champ interdit. L'erreur est visible dans l'error overlay en développement et dans les logs en production.

#### 8.3.5 Caching des `{% query %}`

Le cache des résultats de `{% query %}` fonctionne en deux modes :

**Cache explicite** :

```django
{% query 'posts' from='blog.Post' cache=300 %}  {# Cache 5 minutes #}
{% query 'post' from='blog.Post' get='slug=url.slug' cache=60 cache_key='post:{url.slug}' %}
```

**Cache avec invalidation automatique** : lorsque le cache est activé, le framework enregistre un handler sur les signals `post_save` et `post_delete` du modèle concerné pour invalider les entrées de cache pertinentes. **Limites connues** : les opérations `QuerySet.update()`, `bulk_create()`, `bulk_update()` et le SQL brut ne déclenchent pas les signals Django. Pour ces cas, le développeur doit invalider manuellement :

```python
from mangoflow.cache import invalidate_query_cache

Post.objects.filter(published=False).update(published=True)
invalidate_query_cache('blog.Post')  # Invalide tous les caches {% query %} liés à Post
```

#### 8.3.6 Vues co-localisées (fallback Python)

Lorsque `{% query %}` et `{% fetch %}` ne suffisent pas (logique complexe, appels API externes, agrégations conditionnelles), le développeur peut créer un fichier Python co-localisé avec la page HTML pour fournir le contexte :

```
pages/
  blog/
    index.html          # Template
    index.py            # Vue co-localisée (optionnelle)
```

```python
# pages/blog/index.py
from mangoflow import page_context
from models.blog import Post
from django.db.models import Q, Count, F

@page_context
def context(request):
    """Fournit le contexte pour pages/blog/index.html"""
    trending = Post.objects.filter(
        Q(published=True) & Q(created_at__gte=timezone.now() - timedelta(days=7))
    ).annotate(
        score=F('like_count') * 2 + Count('comments')
    ).order_by('-score')[:10]

    return {
        'trending': trending,
        'categories': Category.objects.annotate(post_count=Count('posts')),
        'user_drafts': Post.objects.filter(author=request.user, published=False) if request.user.is_authenticated else [],
    }
```

Le contexte retourné par `@page_context` est fusionné avec le contexte des `{% query %}` du template. En cas de conflit de nom de variable, la vue co-localisée a la priorité.

**Accès complet à l'API Django** : dans une vue co-localisée, le développeur a accès à tout Django (ORM complet, Q objects, Subquery, raw SQL, services externes, etc.). C'est l'équivalent de `get_context_data()` des class-based views Django.

#### 8.3.7 Gestion du couplage données/template dans `{% query %}`

Le tag `{% query %}` couple la couche de présentation (template) à la couche de données (modèle ORM). Ce couplage est un choix délibéré pour les cas simples, mais il nécessite des garde-fous pour rester maintenable à l'échelle.

**Le problème** : si un modèle est renommé ou restructuré (`Post` → `Article`, `title` → `headline`), les `{% query %}` dans tous les templates doivent être mis à jour.

**Solution 1 — Validation à la compilation** : le compilateur vérifie à chaque démarrage que tous les modèles et champs référencés dans les `{% query %}` existent. Un renommage de modèle ou de champ est détecté **immédiatement** avec une erreur explicite :

```
ERROR in pages/blog/index.html:5
  {% query 'posts' from='blog.Post' filter='title__icontains=search' %}
  Field 'title' does not exist on model 'Article' (renamed from 'Post'?)
  → Did you mean 'headline'?
```

Le serveur dev refuse de démarrer tant que les références cassées ne sont pas corrigées.

**Solution 2 — Commande `mango refactor`** : un outil de refactoring automatique pour les renommages :

```bash
# Renommer un modèle dans tout le projet (models, templates, actions, stores)
mango refactor model blog.Post --rename blog.Article

# Renommer un champ
mango refactor field blog.Article.title --rename headline

# Dry run (affiche les changements sans les appliquer)
mango refactor field blog.Article.title --rename headline --dry-run
```

La commande met à jour automatiquement :
- Les `{% query %}` dans les templates
- Les `{% model_form %}` dans les formulaires
- Les actions Python qui référencent le modèle
- Les stores qui utilisent le modèle
- Les fixtures et les tests

**Stratégie technique de `mango refactor`** :
1. **Fichiers Python** (models, actions, stores, tests) : analyse via l'**AST Python** (`ast.parse`) pour identifier les références exactes au modèle/champ (imports, accès attributs, arguments ORM). Réécriture via `ast.NodeTransformer` — pas de regex fragile.
2. **Templates HTML** : parsing des tags MangoFlow (`{% query %}`, `{% model_form %}`, `{% component %}`) via le **parser de templates Django** pour extraire les références aux modèles et champs. Remplacement ciblé dans les attributs `from=`, `filter=`, `order=`.
3. **Fixtures JSON/YAML** : parsing structuré, remplacement des clés `model` et des noms de champs.
4. **Migrations** : les migrations existantes ne sont **pas modifiées** (elles sont historiques). Une nouvelle migration de renommage est générée automatiquement (`RenameModel` ou `RenameField`).

**Solution 3 — Aliases de modèles** : pour les projets matures où les modèles sont stables mais les templates doivent être découplés :

```python
# app.config.py
config = Config(
    templates=Config.Templates(
        query_aliases={
            'posts': 'blog.Article',          # {% query 'x' from='posts' %} → blog.Article
            'published_posts': 'blog.Article.published_set',  # Manager custom
        },
    ),
)
```

Les aliases agissent comme une couche d'indirection : si le modèle change, seul l'alias dans `app.config.py` doit être mis à jour, pas les templates.

**Solution 4 — Recommandation architecturale : la règle des 3 queries** :

> **Si une page a plus de 3 `{% query %}` ou que les filtres deviennent complexes, migrer vers une vue co-localisée.**

```django
{# ✅ Bon : 1-2 queries simples dans le template #}
{% query 'posts' from='blog.Post' filter='published=True' order='-created_at' limit=10 %}
{% query 'categories' from='blog.Category' %}

{# ❌ Mauvais : trop de queries, filtres complexes → utiliser une vue co-localisée #}
{% query 'posts' from='blog.Post' filter='published=True,author__is_staff=True' annotate='score=Count(likes)+Count(comments)*2' order='-score' %}
{% query 'trending' from='blog.Post' filter='created_at__gte=last_week' annotate='views=Sum(pageviews)' limit=5 %}
{% query 'related' from='blog.Post' filter='tags__in=post.tags.all' exclude='id=post.id' limit=3 %}
{% query 'author_stats' from='blog.Post' filter='author=post.author' annotate='total=Count(id),avg_likes=Avg(like_count)' %}
```

La commande `mango check` émet un **warning** quand une page dépasse 3 `{% query %}` pour encourager la migration vers `@page_context`.

**Comparaison des approches** :

| Complexité de la page | Approche recommandée | Couplage | Testabilité |
|---|---|---|---|
| Simple (liste, détail) | `{% query %}` dans le template | Modéré — détecté à la compilation | Template + `mango check` |
| Moyenne (filtres, agrégations) | Vue co-localisée `@page_context` | Faible — logique en Python | Tests unitaires Python |
| Complexe (multi-sources, APIs) | Vue co-localisée + services | Aucun — pure séparation | Tests unitaires Python |

### 8.4 Système de composants

Les composants sont des fichiers HTML dans `components/` avec props typées, styles scopés et slots :

```html
<!-- components/ui/card.html -->
{% component_def 'card' %}
    {% prop title required %}
    {% prop subtitle default='' %}
    {% prop variant default='default' choices='default,primary,danger' %}

    {% style scoped %}
        .card { border-radius: 12px; transition: transform 0.2s; }
        .card:hover { transform: translateY(-2px); }
        .card--primary { border-left: 4px solid var(--color-primary); }
    {% endstyle %}

    <div class="card card--{{ variant }}">
        <h3>{{ title }}</h3>
        {% if subtitle %}<p class="subtitle">{{ subtitle }}</p>{% endif %}
        {% slot %}{% endslot %}  {# Contenu par défaut #}
        {% slot 'actions' %}{% endslot %}  {# Slot nommé #}
    </div>
{% end_component_def %}
```

Utilisation :

```html
{% component 'ui/card' title='Mon Article' variant='primary' %}
    <p>Contenu de la carte inséré dans le slot par défaut</p>
    {% fill 'actions' %}
        <button>Lire la suite</button>
    {% endfill %}
{% endcomponent %}
```

#### 8.4.1 Composants récursifs

Les composants peuvent s'inclure eux-mêmes pour modéliser des structures arborescentes (commentaires imbriqués, menus hiérarchiques, arbres de fichiers) :

```html
<!-- components/app/comment_tree.html -->
{% component_def 'comment_tree' %}
    {% prop comment required %}
    {% prop depth default=0 %}

    <div class="comment" style="margin-left: {{ depth }}rem">
        <p>{{ comment.author.name }}: {{ comment.content }}</p>
        {% for reply in comment.replies.all %}
            {% component 'app/comment_tree' comment=reply depth=depth|add:1 %}
        {% endfor %}
    </div>
{% end_component_def %}
```

**Protection contre la récursion infinie** : le framework impose une **profondeur maximale de 20 niveaux** pour les composants récursifs. Au-delà, le rendu est interrompu et un warning est émis dans les logs. Cette limite est configurable :

```python
# app.config.py
config = Config(
    templates=Config.Templates(
        max_component_depth=20,  # Profondeur max de récursion des composants
    ),
)
```

En mode dev, un dépassement de la profondeur max affiche une erreur explicite dans l'error overlay avec la chaîne d'inclusion complète.

### 8.5 Réactivité côté client

Les attributs `x-*` ajoutent de la réactivité côté client sans écrire de JavaScript :

| Attribut | Description | Exemple |
|---|---|---|
| `x-data` | Définit un scope réactif | `x-data="{ open: false }"` |
| `x-bind` | Binding d'attribut | `x-bind:class="{ active: open }"` |
| `x-show` | Affichage conditionnel | `x-show="open"` |
| `x-if` | Rendu conditionnel (retire du DOM) | `x-if="user"` |
| `x-for` | Boucle côté client | `x-for="item in items"` |
| `x-text` | Binding de texte | `x-text="count"` |
| `x-html` | Binding de HTML | `x-html="richContent"` |
| `x-on` / `@` | Événement | `@click="open = !open"` |
| `x-model` | Two-way binding | `x-model="search"` |
| `x-transition` | Animation d'entrée/sortie | `x-transition.opacity` |
| `x-ref` | Référence à un élément | `x-ref="input"` |
| `x-store` | Connexion à un store global | `x-store="auth"` |
| `x-action` | Appel d'action serveur | `x-action="blog.create_post"` |
| `x-loading` | Texte pendant le chargement | `x-loading="Envoi..."` |

#### 8.5.1 Langage d'expression

Les expressions dans les attributs `x-*` utilisent un **sous-ensemble sécurisé de JavaScript**. Ce n'est pas du Python — c'est du JavaScript évalué côté client dans le navigateur. Ce choix est délibéré : le développeur n'a pas besoin de connaître JavaScript en profondeur, car les expressions utilisées sont simples et déclaratives, mais le langage d'expression reste interopérable avec l'écosystème navigateur.

**Clarification "Zero JavaScript Required"** : le principe fondateur signifie que le développeur n'a **jamais besoin d'écrire de fichiers JavaScript**, de configurer un bundler, ou d'importer des modules JS. Les micro-expressions dans les attributs `x-*` (comme `open = !open` ou `count + 1`) sont des expressions inline déclaratives, similaires aux expressions dans les attributs HTML (`onclick="..."`) mais avec une syntaxe plus propre et un scope sécurisé.

**Expressions supportées** :

| Type | Exemples | Contexte d'utilisation |
|---|---|---|
| Littéraux | `true`, `42`, `'hello'`, `null`, `[1, 2, 3]`, `{ key: 'value' }` | `x-data`, `x-bind` |
| Accès propriétés | `open`, `user.name`, `items.length`, `items[0]` | Tous les attributs `x-*` |
| Opérateurs | `!open`, `a + b`, `a > b`, `a && b`, `a \|\| b`, `a ? b : c` | `x-show`, `x-bind`, `x-text` |
| Assignation | `open = true`, `count++`, `count += 1` | `@click`, `@input`, `x-on` |
| Appels de méthodes | `$store.cart.add(id)`, `$refs.input.focus()` | `@click`, `x-on` |
| Template literals | `` `Total: ${count}` `` | `x-text`, `x-bind` |

**Expressions interdites** (rejetées par le parser avec une erreur en dev) :

- `eval()`, `Function()`, `setTimeout()`, `setInterval()`
- `import`, `require`
- `fetch()`, `XMLHttpRequest` (utiliser `x-action` pour les appels serveur)
- `document.*`, `window.*` (sauf `$refs`, `$store`, `$el`, les magic properties)
- Déclarations (`var`, `let`, `const`, `function`, `class`)
- Boucles (`for`, `while`) — utiliser `x-for` pour les boucles
- `new` (sauf `new Date()`)

**Magic properties** disponibles dans les expressions :

| Property | Description |
|---|---|
| `$el` | L'élément DOM courant |
| `$refs` | Objet des éléments marqués `x-ref` |
| `$store` | Accès aux stores globaux |
| `$event` | L'événement DOM (dans les handlers `@click`, `@input`, etc.) |
| `$dispatch(name, detail)` | Émet un custom event sur l'élément |
| `$nextTick(callback)` | Exécute après la mise à jour du DOM |
| `$watch(prop, callback)` | Observe un changement de propriété |
| `$action(name, params)` | Appelle une server action programmatiquement |

#### 8.5.2 Résolution des variables

Quand une expression `x-*` référence une variable (comme `open` dans `x-show="open"`), le runtime la résout dans l'ordre suivant :

1. **Scope `x-data` local** : les propriétés définies dans le `x-data` de l'élément courant
2. **Scopes `x-data` parents** : remontée dans le DOM vers les `x-data` ancêtres (bubbling)
3. **Stores globaux** : les stores connectés via `x-store` sur un ancêtre ou via `$store`
4. **Magic properties** : `$el`, `$refs`, `$store`, `$event`, `$dispatch`, etc.

```html
<div x-data="{ theme: 'dark' }">                  <!-- scope parent -->
    <div x-data="{ open: false }">                 <!-- scope local -->
        <button @click="open = !open">Toggle</button>  <!-- open = scope local -->
        <span x-text="theme">dark</span>               <!-- theme = scope parent (bubbling) -->
        <span x-text="$store.cart.count">0</span>       <!-- store global -->
    </div>
</div>
```

**Conflit de nommage** : si une variable existe dans le scope local et dans un scope parent, le scope local a la priorité (comme le scoping de variables en JavaScript).

**Données serveur dans `x-data`** : les variables du contexte template Django peuvent être injectées dans un scope réactif via le filtre `|json` :

```html
<div x-data="{ posts: {{ posts|json }}, selectedId: null }">
    <!-- posts est initialisé avec les données serveur, puis réactif côté client -->
</div>
```

#### 8.5.3 Cycle de vie des composants réactifs

Chaque élément portant un attribut `x-data` crée une **instance réactive** gérée par le runtime. Le cycle de vie est le suivant :

| Phase | Déclencheur | Description |
|---|---|---|
| **init** | Élément ajouté au DOM (ou page load initial) | Le scope `x-data` est évalué, les propriétés sont rendues réactives (Proxy), les bindings `x-bind`, `x-show`, etc. sont appliqués, les watchers sont enregistrés |
| **update** | Mutation d'une propriété réactive | Le runtime recalcule les expressions affectées et met à jour le DOM de manière minimale (seuls les nœuds dépendants sont touchés) |
| **destroy** | Élément retiré du DOM (navigation SPA ou `x-if` false) | Les watchers sont nettoyés, les event listeners retirés, les références libérées. Aucune fuite mémoire |

**Hook `x-init`** : exécute une expression à l'initialisation du composant :

```html
<div x-data="{ query: '' }" x-init="$refs.search.focus()">
    <input x-ref="search" x-model="query" />
</div>
```

**Réinitialisation après navigation SPA** : voir section 11.3.3 pour le comportement lors du morphing DOM. En résumé : les instances avec un `id` stable sont préservées, les autres sont détruites puis recréées.

#### 8.5.4 Gestion des erreurs dans les expressions

**En mode développement (`debug=True`)** :

- Les erreurs d'expression (syntaxe invalide, variable non définie) sont affichées dans l'**error overlay** navigateur avec :
  - Le fichier template source et le numéro de ligne
  - L'expression fautive mise en surbrillance
  - Le message d'erreur JavaScript original
  - Le scope `x-data` courant (pour le debugging)
- Les erreurs sont également loggées dans la console navigateur avec un stack trace
- L'application continue de fonctionner (les autres composants ne sont pas affectés)

**En mode production (`debug=False`)** :

- Les erreurs sont silencieusement capturées et loggées dans la console (`console.warn`)
- Le composant fautif est ignoré (son état n'est pas mis à jour) mais l'application reste fonctionnelle
- Si `error_reporting.sentry_dsn` est configuré, les erreurs client sont reportées à Sentry avec le contexte (URL, expression, scope)

**Erreurs courantes détectées à la compilation (côté serveur, `mango check`)** :

- Utilisation de fonctions interdites (`eval`, `fetch`, etc.)
- Référence à `$store.xxx` sans store `xxx` défini
- Attribut `x-for` sans `x-data` parent contenant l'itérable

### 8.6 Filtres de templates

Tous les filtres Django intégrés sont disponibles, plus des filtres MangoFlow additionnels :

- `{{ text|markdown }}` — Rendu Markdown vers HTML
- `{{ date|timeago }}` — Affichage relatif (« il y a 3 minutes »)
- `{{ number|currency:'XOF' }}` — Formatage monétaire localisé
- `{{ list|json }}` — Sérialisation JSON pour les attributs x-data
- `{{ text|truncate_words:20 }}` — Troncature intelligente

### 8.7 Humanization

Le module `django.contrib.humanize` est activé par défaut et ses filtres sont accessibles sans `{% load humanize %}` :

- `{{ value|intcomma }}` — 1 000 000
- `{{ value|naturaltime }}` — il y a 3 heures
- `{{ value|ordinal }}` — 1er, 2ème
- `{{ value|naturalday }}` — aujourd'hui, hier

---

## 9. Système de Formulaires

### 9.1 Intégration Django Forms

MangoFlow utilise le système de formulaires Django tel quel (Form, ModelForm, Formset) et ajoute une couche de rendu automatique et de validation côté client.

### 9.2 Rendu automatique

```html
<!-- Formulaire lié à une action serveur -->
{% form 'auth.register' %}
    {% field 'email' type='email' placeholder='votre@email.com' %}
    {% field 'password' type='password' min_length=8 %}
    {% field 'password_confirm' type='password' match='password' %}
    {% submit 'Créer mon compte' loading='Création...' %}
{% endform %}
```

Le framework génère automatiquement :

- Le token CSRF
- La validation côté client (déduite des contraintes du modèle et du formulaire Django)
- Les messages d'erreur inline
- L'état de chargement du bouton submit
- La soumission via fetch (sans rechargement de page)

### 9.3 ModelForms automatiques

```html
<!-- Génère un formulaire complet depuis le modèle -->
{% model_form 'blog.Post' action='blog.create_post' exclude='author,slug' %}
```

Le framework inspecte le modèle Django et génère automatiquement les champs avec les types, validations et widgets appropriés.

### 9.4 Formsets

Les formsets Django sont supportés nativement avec une gestion dynamique côté client (ajout/suppression de lignes sans rechargement) :

```html
{% formset 'items' model='order.OrderItem' extra=1 can_delete=True %}
    {% field 'product' type='select' from='product.Product' %}
    {% field 'quantity' type='number' min=1 %}
{% endformset %}
```

### 9.5 Upload de fichiers

Les champs fichier et image sont gérés automatiquement avec prévisualisation, drag & drop, et upload progressif :

```html
{% field 'cover_image' type='image' max_size='5MB' preview=True drag_drop=True %}
{% field 'attachments' type='file' multiple=True accept='.pdf,.docx' %}
```

### 9.6 Widgets custom

Des widgets enrichis sont disponibles en plus des widgets Django standard :

- **rich_text** : Éditeur de texte riche (Markdown ou WYSIWYG)
- **date_picker** : Sélecteur de date localisé
- **color_picker** : Sélecteur de couleur
- **autocomplete** : Champ avec autocomplétion (recherche côté serveur)
- **tags_input** : Saisie de tags avec suggestions
- **phone_input** : Saisie de numéro de téléphone internationalisé

### 9.7 Mapping validation Python → JavaScript

Le framework traduit automatiquement les contraintes des modèles et formulaires Django en validation côté client JavaScript. Voici le mapping complet :

#### 9.7.1 Validators traduits automatiquement

| Contrainte Django (Python) | Validation client (JS) | Méthode de détection |
|---|---|---|
| `CharField(max_length=200)` | `maxlength="200"` + message d'erreur | Champ de modèle |
| `required=True` (champ de formulaire) | `required` + `:invalid` CSS | Attribut de formulaire |
| `MinLengthValidator(8)` | `minlength="8"` + message d'erreur | Validator sur le champ |
| `MaxValueValidator(100)` | `max="100"` + validation JS | Validator sur le champ |
| `MinValueValidator(0)` | `min="0"` + validation JS | Validator sur le champ |
| `EmailField` / `EmailValidator` | `type="email"` + regex JS | Type de champ |
| `URLField` / `URLValidator` | `type="url"` + regex JS | Type de champ |
| `IntegerField` | `type="number" step="1"` | Type de champ |
| `FloatField` / `DecimalField` | `type="number" step="any"` | Type de champ |
| `RegexValidator(r'^[a-z]+$')` | `pattern="^[a-z]+$"` + validation JS | Validator simple |
| `FileExtensionValidator(['pdf', 'doc'])` | `accept=".pdf,.doc"` | Validator sur le champ |
| `{% field 'password_confirm' match='password' %}` | Comparaison JS en temps réel | Attribut `match` du tag |
| `choices=[('a', 'A'), ('b', 'B')]` | `<select>` avec options | Champ avec choices |
| `BooleanField` | `type="checkbox"` | Type de champ |

#### 9.7.2 Validators NON traduits (validation serveur uniquement)

Les validators suivants ne peuvent pas être traduits côté client et sont validés **uniquement côté serveur**. Le formulaire affichera l'erreur après soumission :

| Validator Django | Raison |
|---|---|
| `UniqueValidator` / `unique=True` | Nécessite une requête base de données |
| `validate_password` (similarité avec l'email, dictionnaire de mots courants) | Nécessite un dataset serveur |
| Validators custom avec accès à l'ORM | Logique serveur non transposable |
| `clean()` et `clean_<field>()` du formulaire | Logique métier Python arbitraire |
| Validators conditionnels (cross-field complexe) | Dépendance entre champs non triviale |
| `RegexValidator` avec flags Python spécifiques | Incompatibilité regex Python/JS |

**Comportement** : la validation côté client est une **aide UX**, pas une protection de sécurité. La validation serveur est **toujours exécutée**, même si la validation client passe. En cas de divergence (validation client ok mais serveur ko), les erreurs serveur sont affichées inline dans le formulaire.

#### 9.7.3 Validation asynchrone

Pour les validators nécessitant un appel serveur (unicité d'email, disponibilité d'un username), MangoFlow fournit une validation asynchrone via debounced fetch :

```html
{% field 'username' type='text' validate_async='auth.check_username' debounce=500 %}
```

```python
# actions/auth.py
@action(public=True, rate_limit='30/m')
def check_username(request, username: str):
    if User.objects.filter(username=username).exists():
        return {'valid': False, 'error': 'Ce nom d'utilisateur est déjà pris'}
    return {'valid': True}
```

### 9.8 Formsets dynamiques — Détails techniques

Le runtime client gère l'ajout et la suppression dynamique de lignes de formset sans rechargement de page :

**Ajout d'une ligne** :
1. Le runtime clone le template HTML de la dernière ligne du formset
2. Les attributs `name` et `id` sont renumérotés (`items-0-product` → `items-2-product`)
3. Le management form Django est mis à jour automatiquement (`items-TOTAL_FORMS` est incrémenté)
4. Les bindings réactifs `x-*` sont initialisés sur la nouvelle ligne

**Suppression d'une ligne** :
1. Si `can_delete=True`, un champ caché `items-X-DELETE` est ajouté avec la valeur `on`
2. La ligne est masquée visuellement (pas retirée du DOM, pour que Django la traite correctement)
3. Le management form reste cohérent

**Validation par ligne** : chaque ligne de formset est validée individuellement. Les erreurs sont affichées inline sur la ligne concernée.

**Limite** : le nombre maximum de lignes est contrôlable :

```html
{% formset 'items' model='order.OrderItem' extra=1 can_delete=True max_num=20 min_num=1 %}
```

### 9.9 Formulaires multi-étapes (Wizards)

MangoFlow fournit un système de formulaires multi-étapes pour les processus complexes :

```html
{% wizard 'registration' action='auth.complete_registration' %}
    {% step 'account' title='Compte' %}
        {% field 'email' type='email' %}
        {% field 'password' type='password' %}
    {% endstep %}

    {% step 'profile' title='Profil' %}
        {% field 'first_name' %}
        {% field 'last_name' %}
        {% field 'avatar' type='image' %}
    {% endstep %}

    {% step 'preferences' title='Préférences' %}
        {% field 'language' type='select' choices='i18n.languages' %}
        {% field 'newsletter' type='checkbox' %}
    {% endstep %}
{% endwizard %}
```

**Comportement** :
- Chaque étape est validée côté client avant de passer à la suivante
- Les données sont accumulées dans un store temporaire côté client
- L'action serveur est appelée uniquement à la dernière étape avec toutes les données
- Une barre de progression est générée automatiquement
- Le back/forward entre étapes préserve les données saisies
- Le wizard est accessible au clavier et compatible avec les lecteurs d'écran

**Gestion des erreurs** :
- Si l'action serveur finale échoue (erreur de validation, erreur serveur), le wizard revient à l'**étape concernée** avec les erreurs affichées inline
- Les données de **toutes les étapes sont préservées** dans le store temporaire — l'utilisateur ne perd rien
- Le développeur peut capturer l'erreur : `x-on:error="goToStep($event.detail.step)"` pour naviguer vers l'étape fautive
- Si la connexion est perdue, les données saisies sont **persistées dans sessionStorage** et restaurées au rechargement

```html
{% wizard 'registration' action='auth.complete_registration'
         x-on:error="showStepErrors($event.detail)"
         x-on:success="redirect" %}
    ...
{% endwizard %}
```

---

## 10. Server Actions

### 10.1 Concept

Les server actions sont des fonctions Python décorées, définies dans le dossier `actions/`, qui sont appelées directement depuis les templates HTML via des attributs déclaratifs. Elles remplacent les vues Django pour toute la logique métier interactive.

### 10.2 Définition

```python
# actions/blog.py
from mangoflow import action, redirect, toast, fragment

@action
def create_post(request, title: str, content: str, published: bool = False):
    post = Post.objects.create(
        author=request.user, title=title, content=content, published=published
    )
    toast(request, f'Article "{post.title}" créé !', type='success')
    return redirect(f'/blog/{post.slug}')

@action
def toggle_like(request, post_id: int):
    post = Post.objects.get(id=post_id)
    liked = post.toggle_like(request.user)
    return {'liked': liked, 'count': post.like_count}

@action(auth_required=True, rate_limit='10/m')
def delete_post(request, post_id: int):
    Post.objects.filter(id=post_id, author=request.user).delete()
    toast(request, 'Article supprimé', type='info')
    return redirect('/blog')

@action(realtime=True)
def send_message(request, room_id: str, content: str):
    message = Message.objects.create(
        room=Room.objects.get(id=room_id),
        author=request.user, content=content
    )
    # Broadcast automatique aux clients connectés au room
    return {'message': message}
```

### 10.3 Appel depuis les templates

```html
<!-- Formulaire -->
<form x-action="blog.create_post" x-on:success="redirect">
    <input name="title" required />
    <textarea name="content"></textarea>
    <button type="submit" x-loading="Création...">Créer</button>
</form>

<!-- Action inline -->
<button x-action="blog.toggle_like"
        x-params='{"post_id": {{ post.id }}}'
        x-on:success="$patch">
    {{ post.like_count }}
</button>

<!-- Action avec confirmation -->
<button x-action="blog.delete_post"
        x-confirm="Supprimer cet article ?"
        x-params='{"post_id": {{ post.id }}}'>
    Supprimer
</button>
```

### 10.4 Réponses d'action

| Retour | Comportement côté client |
|---|---|
| `redirect(url)` | Navigation SPA vers l'URL |
| `{'key': value}` | Mise à jour réactive des données bindées |
| `fragment('component', ctx)` | Remplacement d'un fragment HTML |
| `toast(request, msg)` | Notification toast |
| `download(file)` | Téléchargement de fichier |
| `stream(generator)` | Streaming de réponse |

### 10.5 Validation automatique

Les type hints Python sont utilisées pour valider automatiquement les paramètres côté serveur ET générer la validation côté client. Les types supportés sont : `str`, `int`, `float`, `bool`, `list`, `dict`, `Optional`, `Literal`, `Annotated`.

### 10.6 Protocole RPC

Les server actions utilisent un protocole RPC (Remote Procedure Call) simple basé sur HTTP POST + JSON.

#### 10.6.1 Format de requête

```http
POST /_mango/action/blog.create_post HTTP/1.1
Content-Type: application/json
X-MangoFlow-Action: blog.create_post
X-CSRFToken: <token>
Cookie: sessionid=<session>

{
  "params": {
    "title": "Mon article",
    "content": "Contenu...",
    "published": false
  },
  "_meta": {
    "optimistic_id": "tmp-1234",
    "store_versions": { "cart": 5 }
  }
}
```

**Upload de fichiers** : quand un formulaire avec `x-action` contient des champs `<input type="file">`, le runtime envoie la requête en `multipart/form-data` au lieu de JSON :

```http
POST /_mango/action/blog.create_post HTTP/1.1
Content-Type: multipart/form-data; boundary=----MangoFormBoundary
X-MangoFlow-Action: blog.create_post
X-CSRFToken: <token>

------MangoFormBoundary
Content-Disposition: form-data; name="_params"

{"title": "Mon article", "published": false}
------MangoFormBoundary
Content-Disposition: form-data; name="cover_image"; filename="photo.jpg"
Content-Type: image/jpeg

<binary data>
------MangoFormBoundary--
```

Pour les fichiers volumineux (> 5 MB par défaut), le runtime utilise le **chunked upload** : le fichier est découpé en chunks de 1 MB envoyés séquentiellement avec un header `X-MangoFlow-Chunk: {index}/{total}`. Le serveur réassemble les chunks et fournit une barre de progression via les réponses intermédiaires.

#### 10.6.2 Format de réponse

```http
HTTP/1.1 200 OK
Content-Type: application/json
X-MangoFlow-Action-Status: success

{
  "status": "success",
  "data": { "liked": true, "count": 42 },
  "toast": { "message": "Article aimé !", "type": "success", "duration": 3000 },
  "redirect": null,
  "fragment": null,
  "store_updates": { "cart": { "items": [...] } },
  "optimistic_confirm": "tmp-1234"
}
```

**Codes de statut HTTP** :

| Code | Signification |
|---|---|
| `200` | Action exécutée avec succès |
| `400` | Erreur de validation des paramètres |
| `401` | Authentification requise (`auth_required=True`) |
| `403` | Permission refusée (`permissions=[...]`) |
| `404` | Action non trouvée |
| `429` | Rate limit dépassé |
| `500` | Erreur serveur (exception non gérée) |

**Réponse d'erreur de validation (400)** :

```json
{
  "status": "validation_error",
  "errors": {
    "title": ["Ce champ est requis."],
    "content": ["Minimum 10 caractères."]
  }
}
```

Le runtime affiche automatiquement les erreurs inline dans le formulaire si les champs correspondent.

#### 10.6.3 Optimistic Updates

Les mises à jour optimistes permettent de mettre à jour l'UI immédiatement avant la réponse du serveur, puis de confirmer ou rollback :

```html
<button x-action="blog.toggle_like"
        x-params='{"post_id": {{ post.id }}}'
        x-optimistic='{"liked": true, "count": {{ post.like_count }} + 1}'>
    <span x-text="liked ? '❤️' : '🤍'"></span>
    <span x-text="count">{{ post.like_count }}</span>
</button>
```

**Cycle de vie d'un optimistic update** :

1. **Immédiat** : le runtime applique les valeurs de `x-optimistic` au scope réactif local (UI mise à jour instantanément)
2. **Requête** : l'action est envoyée au serveur avec un `optimistic_id` unique
3. **Confirmation** : si le serveur renvoie `optimistic_confirm`, les valeurs optimistes deviennent définitives
4. **Rollback** : si le serveur renvoie une erreur, les valeurs sont restaurées à leur état précédent et un toast d'erreur est affiché

#### 10.6.4 Broadcast des actions realtime

Les actions marquées `@action(realtime=True)` diffusent leur résultat via WebSocket après exécution :

```python
@action(realtime=True, channel='chat/{room_id}')
def send_message(request, room_id: str, content: str):
    message = Message.objects.create(room_id=room_id, author=request.user, content=content)
    return {'message': message}
```

**Sélection des destinataires** :

| Configuration | Destinataires |
|---|---|
| `channel='chat/{room_id}'` | Tous les clients abonnés au channel `chat/<valeur de room_id>` |
| `channel='global'` | Tous les clients connectés |
| `channel='user/{user_id}'` | Un utilisateur spécifique (toutes ses sessions) |
| Pas de `channel` | Tous les clients sur la même page (même URL pattern) |

Le résultat de l'action est sérialisé et envoyé via le `LiveSocket` WebSocket. Les clients reçoivent un événement qu'ils peuvent capturer avec `x-on:action.send_message="..."` ou qui met à jour automatiquement les `{% live_query %}` concernées.

### 10.7 Timeout et transactions

#### 10.7.1 Timeout

**Côté client** : le runtime impose un timeout par défaut de **30 secondes** par appel d'action. Configurable par action :

```html
<button x-action="reports.generate_pdf" x-timeout="120000">Générer PDF</button>
```

Quand le timeout est atteint :
- La requête `fetch` est annulée (`AbortController.abort()`)
- Un toast d'erreur est affiché ("La requête a pris trop de temps")
- Si un optimistic update est en cours, il est rollbacké

**Côté serveur** : le timeout serveur est configurable globalement et par action :

```python
@action(timeout=120)  # 120 secondes max pour cette action
def generate_pdf(request):
    ...
```

Pour les actions longues (génération de fichiers, appels API externes), il est recommandé d'utiliser les tâches asynchrones (Section 32) et de renvoyer un identifiant de tâche pour le suivi.

#### 10.7.2 Transactions de base de données

Par défaut, chaque server action s'exécute dans une **transaction atomique Django** (`transaction.atomic()`). Si une exception est levée, toutes les modifications de base de données sont annulées.

```python
@action
def transfer_funds(request, from_id: int, to_id: int, amount: float):
    # Tout est dans une transaction atomique automatique
    sender = Account.objects.select_for_update().get(id=from_id)
    receiver = Account.objects.select_for_update().get(id=to_id)
    sender.balance -= amount
    receiver.balance += amount
    sender.save()
    receiver.save()
    # Si save() lève une exception, les deux save() sont rollbackés
```

**Désactiver la transaction automatique** :

```python
@action(atomic=False)  # Pas de transaction automatique
def import_large_file(request):
    # Gestion manuelle des transactions si nécessaire
    for batch in read_csv_batches():
        with transaction.atomic():
            Model.objects.bulk_create(batch)
```

### 10.8 Politique de sécurité des actions

#### 10.8.1 Authentification par défaut

**Par défaut, les actions sont publiques** (accessibles sans authentification). Cependant, le framework émet un **warning à la compilation** (`mango check`) pour toute action qui modifie la base de données (détection des appels `create`, `save`, `update`, `delete`) sans `auth_required=True`.

Pour rendre toutes les actions authentifiées par défaut au niveau du projet :

```python
# app.config.py
config = Config(
    actions=Config.Actions(
        auth_required_default=True,  # Toutes les actions requièrent l'auth par défaut
    ),
)
```

Avec ce paramètre, les actions publiques doivent être explicitement marquées :

```python
@action(public=True)  # Explicitement publique malgré le défaut global
def get_public_stats(request):
    ...
```

### 10.9 Streaming de réponse

Pour les actions longues (génération IA, exports de données, rapports PDF), MangoFlow supporte le **streaming de réponse** — une fonctionnalité que Next.js offre via le streaming RSC mais que MangoFlow rend accessible sans React.

#### 10.9.1 Streaming côté serveur

```python
@action(stream=True)
def generate_report(request, report_type: str):
    """Action qui streame sa réponse progressivement."""
    yield stream.status('Chargement des données...')

    data = load_report_data(report_type)
    yield stream.progress(30, 'Données chargées')

    yield stream.status('Génération du rapport...')
    for i, section in enumerate(generate_sections(data)):
        yield stream.html(f'<div class="section">{section}</div>')
        yield stream.progress(30 + (i * 60 // len(data.sections)))

    yield stream.progress(100, 'Terminé')
    yield stream.done({'download_url': '/reports/final.pdf'})
```

#### 10.9.2 Types de messages stream

| Message | Description | Usage côté client |
|---|---|---|
| `stream.status(text)` | Message d'état textuel | Affiché dans l'élément `x-loading` |
| `stream.progress(percent, text?)` | Barre de progression | Met à jour `x-progress` |
| `stream.html(fragment)` | Fragment HTML à insérer | Inséré progressivement dans le DOM |
| `stream.data(dict)` | Données JSON partielles | Met à jour le scope `x-data` réactif |
| `stream.toast(message, type)` | Notification toast | Affichée immédiatement |
| `stream.done(result)` | Fin du stream | Déclenche `x-on:success` |
| `stream.error(message)` | Erreur fatale | Déclenche `x-on:error` |

#### 10.9.3 Côté client

```html
<button x-action="reports.generate_report"
        x-params='{"report_type": "monthly"}'
        x-loading="Préparation..."
        x-on:stream:status="$el.textContent = $event.detail.text"
        x-on:stream:html="$refs.output.insertAdjacentHTML('beforeend', $event.detail.html)"
        x-on:success="window.open($event.detail.download_url)">
    Générer le rapport
</button>

<div x-data="{ progress: 0 }" x-on:stream:progress="progress = $event.detail.percent">
    <progress :value="progress" max="100"></progress>
    <span x-text="progress + '%'"></span>
</div>

<div x-ref="output">
    <!-- Les fragments HTML streamés s'insèrent ici progressivement -->
</div>
```

#### 10.9.4 Protocole technique

Le streaming utilise **Server-Sent Events (SSE)** via le header `Content-Type: text/event-stream`. Chaque message `yield` est envoyé comme un événement SSE :

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream
X-MangoFlow-Action: reports.generate_report

event: status
data: {"text": "Chargement des données..."}

event: progress
data: {"percent": 30, "text": "Données chargées"}

event: html
data: {"html": "<div class=\"section\">...</div>"}

event: done
data: {"download_url": "/reports/final.pdf"}
```

#### 10.9.5 Cas d'usage

| Cas d'usage | Avantage du streaming |
|---|---|
| **Génération IA** (LLM, ChatGPT-like) | L'utilisateur voit la réponse s'écrire progressivement |
| **Export de données** (CSV, PDF, Excel) | Barre de progression réelle pendant la génération |
| **Import de fichiers** | Feedback ligne par ligne pendant le traitement |
| **Calculs longs** (rapports, analytics) | Status updates plutôt qu'un spinner muet pendant 30s |
| **Traitement batch** | Progression par élément traité |

#### 10.9.6 Gestion de la déconnexion SSE

Si la connexion SSE est coupée pendant un stream (réseau instable, navigateur en arrière-plan) :

1. **Côté client** : le runtime utilise `EventSource` qui implémente la **reconnexion automatique** native du protocole SSE. À la reconnexion, le client envoie le header `Last-Event-ID` avec l'identifiant du dernier événement reçu.
2. **Côté serveur** : chaque message `yield` est associé à un `id` incrémental. À la reconnexion, le serveur reprend le stream depuis l'événement suivant le `Last-Event-ID`.
3. **Si le stream est terminé côté serveur** (l'action a fini pendant la déconnexion) : le serveur renvoie directement un événement `done` avec le résultat final.
4. **Timeout** : si la reconnexion n'arrive pas dans les 60 secondes, le serveur annule l'action (si possible) et libère les ressources.

```http
# Reconnexion avec reprise
GET /_mango/stream/reports.generate_report HTTP/1.1
Last-Event-ID: 7

# Le serveur reprend à l'événement 8
event: progress
id: 8
data: {"percent": 80, "text": "Finalisation..."}
```

**Feedback utilisateur** : pendant la déconnexion, un indicateur visuel ("Reconnexion...") est affiché. Les données déjà reçues (fragments HTML, progression) sont préservées.

---

## 11. Client Runtime

### 11.1 Architecture

Le runtime JavaScript embarqué automatiquement dans chaque page est un module écrit en TypeScript et compilé en JavaScript vanilla ES2022. Le runtime est **tree-shakable** : seuls les modules utilisés par la page sont inclus dans le bundle final.

**Budget taille** : l'objectif est de **< 25 KB gzippé** pour le bundle complet (tous modules inclus), et **< 10 KB gzippé** pour le bundle minimal (navigation SPA + réactivité de base, sans WebSocket ni stores).

| Configuration | Modules inclus | Taille cible (gzip) |
|---|---|---|
| **Minimal** (page statique avec navigation SPA) | SPARouter + Transitions | ~5 KB |
| **Standard** (page avec réactivité et actions) | SPARouter + Reactive + ActionClient + Transitions | ~14 KB |
| **Complet** (page avec stores + WebSocket) | Tous les modules | ~22 KB |
| **Dev** (développement uniquement) | Tous + DevTools | ~28 KB (DevTools tree-shaké en prod) |

### 11.2 Modules du runtime

| Module | Taille cible (gzip) | Responsabilité | Inclus si |
|---|---|---|---|
| SPARouter | ~4 KB | Interception liens, fetch fragments, History API, prefetch, scroll restoration | Toujours |
| Reactive | ~5 KB | Parsing x-*, binding DOM, watchers, diff minimal | Page utilise des attributs `x-*` |
| ActionClient | ~3 KB | Appels RPC, CSRF, retry, optimistic updates, file upload | Page utilise `x-action` ou `{% form %}` |
| StoreClient | ~3 KB | Stores globaux, computed, persist localStorage | Page utilise `x-store` ou `$store` |
| LiveSocket | ~3 KB | WebSocket, auto-reconnect, heartbeat, channels, replay | Page utilise `{% live_query %}` ou `{% live_presence %}` |
| Transitions | ~3 KB | Morphing DOM (idiomorph), animations, View Transitions API | Toujours (couplé au SPARouter) |
| DevTools | ~5 KB | Error overlay, HMR, inspecteur | Dev uniquement, tree-shaké en prod |

**Stratégie de taille et dé-risquage** :

Le module **Reactive** (~5 KB, le plus complexe) est basé sur **petite-vue** (https://github.com/vuejs/petite-vue, ~6 KB gzip), une distribution minimale de Vue.js créée par Evan You (créateur de Vue.js). Ce choix dé-risque significativement le développement :

| Aspect | Construire from scratch | Basé sur petite-vue |
|---|---|---|
| Temps de développement du moteur réactif | 8-12 semaines | 2-3 semaines (adaptation) |
| Bugs de réactivité | Inévitables les premiers mois | Moteur éprouvé par la communauté Vue |
| Syntaxe `x-*` | À inventer et documenter | Proche de la syntaxe `v-` de Vue (familière à des millions de devs) |
| Proxy-based reactivity | À implémenter | Déjà implémenté et testé |
| Taille | Risque de dépassement | Connu et contrôlé (~6 KB) |

**Adaptations de petite-vue pour MangoFlow** :
- Renommage des directives `v-*` en `x-*` (convention MangoFlow)
- Ajout des magic properties MangoFlow (`$store`, `$action`, `$dispatch`)
- Intégration avec le SPARouter (préservation d'état au morphing)
- Suppression des fonctionnalités non utilisées (tree-shaking)

**Les autres modules** sont des implémentations simples et ciblées :
- **SPARouter** : ~200 lignes de TypeScript (fetch + History API + IntersectionObserver)
- **ActionClient** : ~150 lignes (fetch wrapper avec CSRF + retry + SSE streaming)
- **StoreClient** : ~100 lignes (Proxy wrapper + localStorage + événements)
- **LiveSocket** : ~150 lignes (WebSocket natif + reconnexion + heartbeat)
- **Transitions** : idiomorph (~2.5 KB, librairie existante) + ~50 lignes de glue
- **Shared kernel** : ~100 lignes (event bus, DOM utils)

**Budget validé** :

| Module | Librairie existante | Code custom | Total estimé (gzip) |
|---|---|---|---|
| Reactive | petite-vue (~6 KB) | ~0.5 KB adaptations | ~5 KB (tree-shaké) |
| SPARouter | — | ~1.5 KB | ~4 KB (+ prefetch) |
| Transitions | idiomorph (~2.5 KB) | ~0.3 KB | ~3 KB |
| ActionClient | — | ~1.2 KB | ~3 KB (+ SSE streaming) |
| StoreClient | — | ~0.8 KB | ~3 KB (+ persist) |
| LiveSocket | — | ~1 KB | ~3 KB (+ replay) |
| Shared kernel | — | ~0.5 KB | ~0.5 KB |
| **Total complet** | | | **~21.5 KB** |

La dépendance sur petite-vue et idiomorph (deux librairies éprouvées et maintenues) réduit le code custom à ~5.8 KB, ce qui rend le budget réaliste et le développement faisable dans les délais de la Phase 1.

### 11.3 Navigation SPA

Le router côté client fonctionne ainsi :

- Interception de tous les clics sur les liens internes (`<a href>` vers le même domaine)
- Envoi d'un fetch avec l'en-tête `X-MangoFlow-SPA: true`
- Réception du fragment HTML (contenu de la page, sans layout)
- Morphing DOM intelligent (comparaison old/new DOM, mise à jour minimale)
- Mise à jour de l'URL via `History.pushState`
- Gestion du back/forward via `popstate`
- Restauration de la position de scroll (voir 11.3.3)

#### 11.3.1 Algorithme de Morphing DOM

Le morphing DOM est le mécanisme central de la navigation SPA. Au lieu de remplacer brutalement le contenu (`innerHTML`), le framework effectue une mise à jour minimale du DOM existant pour préserver l'état du navigateur (focus, sélections, animations en cours, positions de scroll internes).

**Librairie utilisée** : MangoFlow utilise **idiomorph** (https://github.com/bigskysoftware/idiomorph) comme algorithme de morphing. Ce choix est motivé par :
- Algorithme de matching par `id` et par structure (meilleur que morphdom pour les listes réordonnées)
- Support natif des éléments `<head>` (merge des `<meta>`, `<link>`, `<style>`)
- Taille légère (~2.5 KB gzippé, inclus dans le budget du module Transitions)
- Pas de dépendances

**Processus de morphing lors d'une navigation SPA** :

1. Le serveur renvoie le fragment HTML de la nouvelle page (contenu du `{% page %}`, sans layout)
2. Le runtime parse le fragment en un DocumentFragment
3. idiomorph compare l'ancien contenu du point d'insertion `{% page %}` avec le nouveau fragment
4. Les nœuds identiques sont conservés, les différences sont appliquées de manière minimale
5. Les callbacks post-morph sont exécutés (réinitialisation des composants réactifs si nécessaire)

#### 11.3.2 Gestion des cas limites du morphing

| Cas limite | Comportement |
|---|---|
| **Champs de formulaire avec focus** | Le focus et la valeur saisie sont préservés si l'élément existe toujours après morph. Si l'élément disparaît, le focus est déplacé au premier élément focusable |
| **Éléments `<video>` / `<audio>` en lecture** | Marqués avec `data-mango-persist`, ils sont exclus du morphing et conservés tels quels |
| **Iframes** | Les iframes sont exclues du morphing par défaut (même origine ou cross-origin). Marquées `data-mango-persist` automatiquement |
| **Animations CSS en cours** | Les éléments en cours d'animation conservent leur état. Le morph attend la fin des transitions CSS via `transitionend` avant de supprimer un élément sortant |
| **Éléments third-party** (widgets externes, maps) | Le développeur peut marquer un élément avec `data-mango-persist` pour l'exclure du morphing |
| **Listes réordonnées** | idiomorph utilise les `id` pour identifier et réordonner les éléments sans les recréer |

```html
<!-- Exclure un élément du morphing -->
<div data-mango-persist>
    <iframe src="https://maps.google.com/..."></iframe>
</div>

<!-- Forcer le remplacement complet (pas de morph) -->
<div data-mango-replace>
    <!-- Ce bloc sera toujours remplacé intégralement -->
</div>
```

#### 11.3.3 Interaction morphing / états réactifs `x-data`

La préservation de l'état réactif `x-data` lors du morphing suit ces règles :

**Éléments avec un `id` stable** : si un élément `x-data` a un `id` et qu'un élément avec le même `id` existe dans le nouveau DOM, son état réactif est **préservé**. Le DOM est morphé mais l'instance réactive est conservée :

```html
<!-- Avant morph -->
<div id="sidebar" x-data="{ open: true }">...</div>

<!-- Après morph : l'état { open: true } est préservé car l'id est stable -->
<div id="sidebar" x-data="{ open: false }">...</div>  <!-- false ignoré, true conservé -->
```

**Éléments sans `id`** : si l'élément `x-data` n'a pas d'`id`, le morphing le considère comme nouveau. L'ancienne instance réactive est détruite et une nouvelle est créée avec les valeurs par défaut du nouveau template.

**Nouveaux éléments `x-data`** : les éléments `x-data` présents dans le nouveau DOM mais absents de l'ancien sont initialisés normalement.

**Éléments `x-data` supprimés** : les instances réactives des éléments disparus sont détruites et leurs watchers sont nettoyés pour éviter les fuites mémoire.

**Recommandation** : toujours mettre un `id` sur les éléments `x-data` dont l'état doit survivre à la navigation SPA :

```html
<div id="search-panel" x-data="{ query: '', results: [] }">
    <!-- L'état de recherche survit à la navigation -->
</div>
```

#### 11.3.4 Restauration de la position de scroll

Le runtime gère automatiquement la position de scroll lors de la navigation :

- **Navigation vers une nouvelle page** : scroll en haut de la page (`scrollTo(0, 0)`)
- **Navigation avec ancre** (`/page#section`) : scroll vers l'ancre
- **Back/forward (popstate)** : la position de scroll précédente est restaurée depuis un cache en mémoire (associé à chaque entrée `history.state`)
- **Opt-out** : l'attribut `data-mango-no-scroll` sur un lien désactive le scroll automatique pour cette navigation

```html
<!-- Ne pas scroller en haut lors de cette navigation -->
<a href="/blog?page=2" data-mango-no-scroll>Page suivante</a>
```

### 11.4 Prefetching

Trois stratégies de prefetch configurables :

- **viewport** : Les liens visibles dans le viewport sont prefetchés après 100ms (IntersectionObserver). C'est le défaut.
- **hover** : Les liens sont prefetchés au survol de la souris (mouseover).
- **none** : Pas de prefetch automatique. Utile pour les connexions lentes.

### 11.5 View Transitions

Le framework utilise l'API View Transitions (avec fallback) pour des transitions de page fluides. Les animations sont configurables via CSS :

```css
/* Transition par défaut : fondu enchainé */
::view-transition-old(root) { animation: fade-out 150ms ease; }
::view-transition-new(root) { animation: fade-in 150ms ease; }

/* Transition slide pour une section spécifique */
.blog-content { view-transition-name: blog-content; }
```

### 11.6 Progressive Enhancement

MangoFlow est conçu pour que le cœur fonctionnel de l'application soit accessible sans JavaScript, tout en offrant une expérience enrichie quand le runtime est disponible. Voici le détail honnête de ce qui fonctionne dans chaque mode :

#### Ce qui fonctionne SANS JavaScript (mode MPA)

| Fonctionnalité | Comportement sans JS |
|---|---|
| **Navigation** | Liens `<a href>` classiques, rechargement complet de page |
| **Formulaires `{% form %}`** | Soumission HTML standard (`POST`), rechargement complet, erreurs affichées après rechargement |
| **`{% query %}`** | Les données sont rendues côté serveur — aucun impact |
| **Composants** | Le HTML est rendu côté serveur — les slots, props fonctionnent |
| **Layouts** | Cascade complète, rendu serveur — aucun impact |
| **Guards** | Exécutés côté serveur — aucun impact |
| **Auth** | Login/logout fonctionnent via soumission de formulaire classique |
| **Pagination `numbered` / `simple`** | Liens `<a>` vers les pages — fonctionne |
| **SEO** | Toutes les meta sont rendues côté serveur |
| **i18n** | Rendu côté serveur — fonctionne |

#### Ce qui nécessite JavaScript (dégradé ou inactif sans JS)

| Fonctionnalité | Comportement sans JS |
|---|---|
| **Navigation SPA** | Dégradée en navigation classique (rechargement complet) |
| **Attributs `x-data`, `x-show`, `x-for`, `x-bind`** | Ignorés — l'état initial rendu par le serveur est affiché, mais pas d'interactivité |
| **`x-action` (actions inline)** | Inactif — les boutons avec `x-action` ne fonctionnent pas. **Solution** : fournir un `<form>` avec `method="post"` comme fallback |
| **Toasts / notifications** | Non affichés (les messages flash Django sont accessibles via le template standard) |
| **Live queries (WebSocket)** | Inactives — les données affichées sont celles du rendu initial |
| **Stores côté client** | Inactifs |
| **Pagination `infinite` / `load_more`** | Inactives — **fournir un fallback `numbered`** |
| **Formsets dynamiques** (ajout/suppression) | Inactifs — le formulaire initial fonctionne mais pas l'ajout de lignes |
| **Upload drag & drop / progressif** | Dégradé en `<input type="file">` standard |
| **Transitions / animations** | Absentes |
| **Prefetching** | Inactif |

#### Recommandation

Pour les applications nécessitant un fonctionnement sans JavaScript (accessibilité stricte, environnements contraints), le développeur doit :
1. Tester régulièrement avec JavaScript désactivé
2. Fournir des `<noscript>` alternatives pour les fonctionnalités critiques
3. Utiliser `{% form %}` avec `method="post"` plutôt que `x-action` seul pour les actions essentielles
4. Privilégier la pagination `numbered` plutôt que `infinite`

---

## 12. State Management

### 12.1 Stores

Les stores sont définis en Python dans le dossier `stores/` et synchronisés automatiquement côté client :

```python
# stores/cart.py
from mangoflow import store, computed, persist

@store
@persist  # Persiste dans localStorage
class CartStore:
    items: list[dict] = []

    @computed
    def total(self) -> float:
        return sum(item['price'] * item['quantity'] for item in self.items)

    @computed
    def count(self) -> int:
        return sum(item['quantity'] for item in self.items)

    def add_item(self, product_id: int, quantity: int = 1):
        # Logique d'ajout...
        pass

    def remove_item(self, product_id: int):
        self.items = [i for i in self.items if i['product_id'] != product_id]

    def clear(self):
        self.items = []
```

### 12.2 Utilisation dans les templates

```html
<div x-store="cart">
    <span x-text="count">0</span> articles
    <span x-text="total | currency:'XOF'">0 FCFA</span>
    <button @click="$store.cart.add_item({{ product.id }})">Ajouter</button>
    <button @click="$store.cart.clear()">Vider le panier</button>
</div>
```

### 12.3 Stores serveur

Pour les données partagées entre clients (ex : nombre d'utilisateurs connectés), les stores serveur sont synchronisés via WebSocket :

```python
@store(server=True, channel='global')
class OnlineStore:
    online_count: int = 0
    # Mis à jour côté serveur, broadcast auto aux clients
```

### 12.4 Architecture technique des stores

#### 12.4.1 Architecture des stores : Mutation Patterns (zéro transpilation)

Les stores MangoFlow adoptent un modèle **purement déclaratif** basé sur des **Mutation Patterns** pré-construits. Il n'y a **aucune transpilation de Python en JavaScript** — ni complète, ni partielle. Les mutations et computed sont exprimés via des opérateurs déclaratifs que le framework implémente nativement en Python ET en JavaScript.

**Principe fondamental** : le store Python est une **déclaration de schéma et d'opérations**, pas du code à transpiler. Le framework embarque des implémentations jumelles (Python + JS) pour chaque opération.

```python
# stores/cart.py
from mangoflow import store, persist, computed, mutations

@store
@persist
class CartStore:
    # ── State : propriétés typées avec valeurs par défaut ──
    items: list[dict] = []
    currency: str = 'XOF'

    # ── Computed : expressions déclaratives ──
    total = computed.sum('items', 'price * quantity')
    count = computed.sum('items', 'quantity')
    is_empty = computed.expr('len(items) == 0')

    # ── Mutations : opérations pré-construites (exécutées côté client) ──
    remove_item = mutations.filter_out('items', by='product_id')
    update_quantity = mutations.update_where('items', match='product_id', set='quantity')
    clear = mutations.reset('items')
    set_currency = mutations.set('currency')
```

```python
# actions/cart.py (logique métier — exécutée côté serveur)
@action
def add_to_cart(request, product_id: int, quantity: int = 1):
    product = Product.objects.get(id=product_id)
    return store_update('cart', mutations.append('items', {
        'product_id': product.id,
        'name': product.name,
        'price': float(product.price),
        'quantity': quantity,
    }))
```

**Quatre types de membres, séparation totale** :

| Type | Syntaxe | Où ça s'exécute | Transpilation nécessaire ? |
|---|---|---|---|
| **State** | Propriétés typées | Client (JS) | Non — déclaration pure |
| **Computed** | `computed.sum(...)`, `computed.expr(...)` | Client (JS) | Non — opérateurs pré-implémentés en JS |
| **Mutation** | `mutations.set(...)`, `mutations.filter_out(...)` | Client (JS) | Non — opérateurs pré-implémentés en JS |
| **Logique métier** | `@action` dans `actions/` | Serveur (Python) | Non — Python pur |

#### Mutation Patterns disponibles

Le framework fournit un ensemble fini d'opérations de mutation, chacune implémentée **nativement** en Python et en JavaScript (pas de transpilation, pas de divergence) :

| Pattern | Syntaxe Python | Effet | Équivalent JS généré |
|---|---|---|---|
| **set** | `mutations.set('field')` | Assigne une valeur à un champ | `this.field = value` |
| **reset** | `mutations.reset('field')` | Réinitialise à la valeur par défaut | `this.field = defaultValue` |
| **toggle** | `mutations.toggle('field')` | Inverse un booléen | `this.field = !this.field` |
| **increment** | `mutations.increment('field', by=1)` | Incrémente un nombre | `this.field += 1` |
| **decrement** | `mutations.decrement('field', by=1)` | Décrémente un nombre | `this.field -= 1` |
| **append** | `mutations.append('list_field')` | Ajoute un élément à une liste | `this.list_field.push(value)` |
| **prepend** | `mutations.prepend('list_field')` | Ajoute au début d'une liste | `this.list_field.unshift(value)` |
| **filter_out** | `mutations.filter_out('list_field', by='key')` | Supprime par clé | `this.list_field = this.list_field.filter(...)` |
| **update_where** | `mutations.update_where('list_field', match='key', set='field')` | Met à jour un élément par clé | `this.list_field.find(...).field = value` |
| **sort** | `mutations.sort('list_field', by='field', desc=False)` | Trie une liste | `this.list_field.sort(...)` |
| **clear_all** | `mutations.clear_all()` | Réinitialise tout le store | Tous les champs à leur valeur par défaut |
| **merge** | `mutations.merge('dict_field')` | Fusionne un dict dans un champ | `Object.assign(this.dict_field, value)` |

#### Computed Patterns disponibles

| Pattern | Syntaxe Python | Effet | Équivalent JS |
|---|---|---|---|
| **sum** | `computed.sum('list', 'field')` | Somme d'un champ sur une liste | `this.list.reduce((s, i) => s + i.field, 0)` |
| **sum (expression)** | `computed.sum('list', 'price * qty')` | Somme d'une expression | `this.list.reduce((s, i) => s + i.price * i.qty, 0)` |
| **count** | `computed.count('list')` | Nombre d'éléments | `this.list.length` |
| **count_where** | `computed.count_where('list', 'active == True')` | Comptage conditionnel | `this.list.filter(i => i.active).length` |
| **min / max** | `computed.min('list', 'price')` | Min/max d'un champ | `Math.min(...this.list.map(i => i.price))` |
| **any / all** | `computed.any('list', 'active')` | Test booléen | `this.list.some(i => i.active)` |
| **expr** | `computed.expr('len(items) > 0')` | Expression simple | `this.items.length > 0` |
| **format** | `computed.format('{total} {currency}')` | Formatage de string | `` `${this.total} ${this.currency}` `` |

Le langage d'expression dans `computed.expr()` et les conditions (`count_where`, `any`) supporte un **micro-DSL arithmétique** parsé par un parser simple (pas un AST Python complet) avec des implémentations jumelles Python/JS.

**Table de traduction complète du micro-DSL** :

| Syntaxe DSL (Python-like) | Traduction JavaScript | Exemple |
|---|---|---|
| `field` | `this.field` | `count` → `this.count` |
| `item.sub` | `item.sub` | `item.price` → `item.price` |
| `len(field)` | `this.field.length` | `len(items)` → `this.items.length` |
| `True` / `False` | `true` / `false` | — |
| `None` | `null` | — |
| `and` / `or` / `not` | `&&` / `\|\|` / `!` | `active and visible` → `this.active && this.visible` |
| `==` / `!=` | `===` / `!==` | (comparaison stricte en JS) |
| `>`, `<`, `>=`, `<=` | `>`, `<`, `>=`, `<=` | — |
| `+`, `-`, `*`, `/` | `+`, `-`, `*`, `/` | `price * quantity` → `this.price * this.quantity` |
| `%` (modulo) | `%` | — |
| `'string'` / `"string"` | `'string'` / `"string"` | — |
| nombres (`42`, `3.14`) | `42`, `3.14` | — |

**Fonctions supportées dans le DSL** :

| Fonction DSL | Python | JavaScript |
|---|---|---|
| `len(x)` | `len(x)` | `x.length` |
| `abs(x)` | `abs(x)` | `Math.abs(x)` |
| `round(x)` | `round(x)` | `Math.round(x)` |
| `min(x, y)` | `min(x, y)` | `Math.min(x, y)` |
| `max(x, y)` | `max(x, y)` | `Math.max(x, y)` |
| `str(x)` | `str(x)` | `String(x)` |
| `int(x)` | `int(x)` | `parseInt(x)` |
| `float(x)` | `float(x)` | `parseFloat(x)` |

**Non supporté dans le DSL** (erreur à la compilation) : appels de méthodes (`.lower()`, `.split()`), imports, try/except, boucles, compréhensions de listes. Pour ces cas, utiliser un Computed Pattern pré-construit ou une `@action` serveur.

#### Pourquoi les Mutation Patterns éliminent le risque de transpilation

| Risque identifié | Comment les Mutation Patterns le résolvent |
|---|---|
| **Divergence Python/JS** (flottants, None vs null) | Chaque pattern a une implémentation native Python ET JS, testée unitairement dans les deux langages |
| **Sous-ensemble Python imprévisible** | Pas de sous-ensemble — un ensemble fini d'opérations documentées |
| **Messages d'erreur cryptiques** | Si le développeur a besoin d'une opération non-listée, le message est clair : "utiliser `@action`" |
| **Transpileur AST à construire** | Aucun transpileur nécessaire — les patterns sont des fonctions pré-construites |
| **Edge cases non couverts** | Les patterns couvrent ~95% des mutations de stores courantes. Les 5% restants passent par `@action` (serveur) |

#### Cas avancés : au-delà des patterns

Si un pattern n'existe pas pour une mutation complexe, **utiliser une server action** :

```python
# Cette logique ne peut pas être un pattern client → c'est une action serveur
@action
def apply_discount(request, code: str):
    discount = Discount.objects.get(code=code)  # Accès DB
    cart = get_store(request, 'cart')
    for item in cart.items:
        if discount.applies_to(item['product_id']):  # Logique métier
            item['price'] *= (1 - discount.percentage / 100)
    return store_update('cart', cart)
```

**Utilisation dans les templates** (inchangé) :

```html
<div x-store="cart">
    <!-- Mutations locales (instantanées, côté client) -->
    <button @click="$store.cart.remove_item({{ item.product_id }})">Supprimer</button>
    <button @click="$store.cart.clear()">Vider</button>
    <button @click="$store.cart.set_currency('EUR')">EUR</button>

    <!-- Action serveur (appel RPC) -->
    <button x-action="cart.add_to_cart" x-params='{"product_id": {{ product.id }}}'>Ajouter</button>

    <span x-text="$store.cart.count">0</span> articles —
    <span x-text="$store.cart.total">0</span> {{ currency }}
</div>
```

#### 12.4.2 Mécanisme de propagation serveur → client

La synchronisation des stores se fait via **trois canaux complémentaires** :

| Canal | Direction | Déclencheur | Latence |
|---|---|---|---|
| **Réponse d'action** | Serveur → Client | Une server action modifie un store | ~100ms (latence réseau) |
| **WebSocket** | Serveur → Client(s) | Un store `server=True` est modifié côté serveur | ~50ms (temps réel) |
| **Initialisation** | Serveur → Client | Chargement de page (premier rendu) | 0ms (inclus dans le HTML) |

**Réponse d'action** : quand une server action (ou une méthode `@server` d'un store) modifie l'état d'un store, le serveur inclut le delta de l'état dans la réponse JSON :

```json
{
  "result": { "success": true },
  "store_updates": {
    "cart": {
      "items": [{"product_id": 42, "price": 1500, "quantity": 1}]
    }
  }
}
```

Le runtime client applique les mises à jour et recalcule les `computed` affectés.

**WebSocket** : les stores `server=True` utilisent un channel WebSocket dédié. Quand le store est modifié côté serveur (par n'importe quel processus), le framework broadcast le delta à tous les clients abonnés.

**Initialisation** : au premier rendu, l'état initial des stores est sérialisé dans un `<script>` inline dans le HTML :

```html
<script data-mango-stores>
  window.__MANGO_STORES__ = { "cart": { "items": [] }, "auth": { "user": null } };
</script>
```

#### 12.4.3 Persistance localStorage et migration de schéma

Les stores marqués `@persist` sont sauvegardés dans `localStorage` après chaque mutation. Le format est :

```json
{
  "_v": 1,
  "_store": "cart",
  "state": { "items": [...] }
}
```

**Migration de schéma** : le champ `_v` est un numéro de version dérivé du hash de la structure du store (propriétés + types). Si la structure du store change entre deux déploiements :

1. Le runtime détecte un mismatch de version au chargement
2. Si un `migrate` est défini sur le store, il est exécuté pour transformer l'ancien state
3. Sinon, l'ancien state est **supprimé** et remplacé par les valeurs par défaut

```python
@store
@persist
class CartStore:
    items: list[dict] = []
    currency: str = 'XOF'  # Nouveau champ ajouté en v2

    @staticmethod
    def migrate(old_state: dict, old_version: int) -> dict:
        """Migre l'état persisté depuis une ancienne version."""
        if old_version < 2:
            old_state['currency'] = 'XOF'  # Valeur par défaut pour l'ancien state
        return old_state
```

#### 12.4.4 Résolution de conflits pour les stores serveur

Les stores `server=True` partagés entre clients utilisent une stratégie **last-write-wins** par défaut :

- Chaque mutation porte un timestamp serveur
- En cas de mutations concurrentes, la dernière reçue par le serveur l'emporte
- Les clients reçoivent l'état résolu via WebSocket

Pour les cas nécessitant une résolution plus fine :

```python
@store(server=True, channel='global', conflict='merge')
class CollaborativeStore:
    editors: dict = {}

    def resolve_conflict(self, local_state, remote_state):
        """Merge custom : fusionne les dictionnaires plutôt que last-write-wins."""
        return {**local_state, 'editors': {**local_state['editors'], **remote_state['editors']}}
```

| Stratégie | Comportement | Cas d'usage |
|---|---|---|
| `last_write_wins` (défaut) | Le dernier état reçu écrase le précédent | Compteurs, flags, données simples |
| `merge` | Appelle `resolve_conflict()` pour fusionner | Données collaboratives, dictionnaires partagés |
| `server_authoritative` | Le serveur est toujours la source de vérité, les clients ne peuvent que lire | Données en lecture seule (stats, config) |

---

## 13. Authentification et Autorisation

### 13.1 Modèle utilisateur

MangoFlow fournit un modèle utilisateur étendu par défaut basé sur `AbstractUser` de Django, avec email comme identifiant principal :

```python
# models/user.py (généré au scaffolding)
from mangoflow.auth import AbstractUser

class User(AbstractUser):
    # Email est déjà le USERNAME_FIELD
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    bio = models.TextField(blank=True)
    # Ajoutez vos champs custom ici
```

### 13.2 Système d'authentification

Le framework fournit des pages, actions et composants pré-construits :

- **Pages** : login, register, logout, forgot-password, reset-password, verify-email
- **Actions** : auth.login, auth.register, auth.logout, auth.forgot_password, auth.reset_password
- **Composants** : login_form, register_form, user_menu, avatar
- **Guards** : require_auth, require_role, require_permission

### 13.3 Providers OAuth

Les providers OAuth sont configurés dans `app.config.py` et fonctionnent sans code additionnel :

- Google, GitHub, Facebook, Twitter/X, Apple, Microsoft
- Providers OIDC custom

### 13.4 Permissions et rôles

Le système de permissions Django est entièrement accessible, avec des helpers MangoFlow :

```python
# Dans les guards
@guard
def require_permission(request, perm='blog.add_post'):
    if not request.user.has_perm(perm):
        return redirect('/403')
```

```html
<!-- Dans les templates -->
{% if user|has_perm:'blog.change_post' %}
    <button x-action="blog.edit_post">Modifier</button>
{% endif %}
```

```python
# Dans les actions
@action(permissions=['blog.delete_post'])
def delete_post(request, post_id: int):
    ...
```

### 13.5 Gestion des mots de passe

Tous les validateurs de mots de passe Django sont disponibles et configurables via `app.config.py`. Le framework ajoute un indicateur de force de mot de passe côté client.

### 13.6 Authentification multi-facteurs (2FA/MFA)

MangoFlow intègre nativement le support 2FA/MFA, sans package tiers. C'est un différenciateur majeur : Next.js, Nuxt et la plupart des frameworks ne fournissent aucun système d'auth, encore moins du MFA.

#### 13.6.1 Configuration

```python
# app.config.py
config = Config(
    auth=Config.Auth(
        mfa=Config.MFA(
            enabled=True,
            methods=['totp', 'email', 'sms'],  # Méthodes disponibles
            required_for=['admin', 'staff'],     # Groupes Django qui doivent activer le MFA
            grace_period=30,                      # Jours avant que le MFA devienne obligatoire
            remember_device=True,                 # "Faire confiance à cet appareil" pendant N jours
            remember_duration=30,                 # Durée de la confiance (jours)
            # Provider SMS (requis si 'sms' dans methods)
            sms_provider=Config.SMS(
                backend='twilio',         # twilio | vonage | ovh | custom
                account_sid='ACXXXX',     # Ou MANGO_SMS_ACCOUNT_SID en .env
                auth_token='secret',      # Ou MANGO_SMS_AUTH_TOKEN en .env
                from_number='+221XXXXXX', # Numéro expéditeur
            ),
        ),
    ),
)
```

#### 13.6.2 Méthodes supportées

| Méthode | Description | Dépendance |
|---|---|---|
| **TOTP** (Time-based OTP) | Google Authenticator, Authy, 1Password — standard RFC 6238 | Aucune (implémentation native) |
| **Email OTP** | Code à 6 chiffres envoyé par email | Backend email configuré |
| **SMS OTP** | Code à 6 chiffres envoyé par SMS | Provider SMS configurable (Twilio, Vonage, etc.) |
| **WebAuthn / Passkeys** | Clés de sécurité (YubiKey), biométrie (Touch ID, Face ID) | Navigateur compatible |
| **Codes de récupération** | 10 codes à usage unique générés à l'activation | Aucune |

#### 13.6.3 Flux utilisateur

**Activation du MFA** (pages et composants pré-construits) :

1. L'utilisateur accède à `/account/security`
2. Il choisit une méthode (TOTP, email, SMS, WebAuthn)
3. Pour TOTP : QR code affiché, l'utilisateur scanne avec son app, saisit le code de vérification
4. 10 codes de récupération sont générés et affichés (téléchargeables)
5. MFA activé

**Vérification au login** :

1. L'utilisateur saisit email + mot de passe (étape 1 classique)
2. Si MFA activé, redirection vers la page de vérification
3. L'utilisateur saisit son code TOTP/email/SMS ou utilise sa clé de sécurité
4. Session créée avec le flag `mfa_verified=True`

**Dans les guards** :

```python
@guard
def require_mfa(request):
    """Exige que l'utilisateur ait vérifié le MFA pour cette session."""
    if not request.session.get('mfa_verified'):
        return redirect('/auth/mfa-verify', next=request.path)
```

#### 13.6.4 API pour les développeurs

```python
from mangoflow.auth.mfa import (
    is_mfa_enabled, enable_totp, verify_totp,
    generate_recovery_codes, verify_recovery_code,
)

# Vérifier si un utilisateur a le MFA activé
if is_mfa_enabled(user):
    ...

# Activer TOTP pour un utilisateur (retourne le secret + QR code URI)
secret, qr_uri = enable_totp(user)

# Vérifier un code TOTP
is_valid = verify_totp(user, code='123456')
```

#### 13.6.5 Stockage sécurisé

- Les secrets TOTP sont chiffrés en base de données via `django.core.signing`
- Les codes de récupération sont hashés (bcrypt) — non récupérables en clair après affichage initial
- Les tentatives échouées sont rate-limitées (5 tentatives, puis blocage de 15 minutes)

### 13.7 Sessions

Les backends de session Django sont tous supportés : base de données, cache, fichier, cookie signé. Le framework ajoute le support JWT optionnel pour les API stateless.

---

## 14. Sécurité

### 14.1 Protections intégrées

MangoFlow hérite de toutes les protections de sécurité de Django et les étend pour le contexte SPA.

#### 14.1.1 Protection CSRF

Le token CSRF est automatiquement injecté dans tous les formulaires (`{% form %}`) et envoyé avec chaque appel d'action via le runtime JavaScript. Aucune configuration nécessaire.

#### 14.1.2 Protection XSS

L'échappement automatique des templates Django s'applique. Le système de protection XSS couvre trois surfaces d'attaque :

**Templates Django** : l'auto-escaping Django est actif par défaut. `{{ variable }}` échappe le HTML. `{{ variable|safe }}` et `{% autoescape off %}` désactivent l'échappement explicitement.

**Expressions `x-*`** : les expressions dans les attributs `x-*` sont évaluées dans un **sandbox JavaScript** qui interdit l'accès au DOM global (`document`, `window`), aux APIs réseau (`fetch`, `XMLHttpRequest`) et aux fonctions dangereuses (`eval`, `Function`). Si du contenu utilisateur est injecté dans un attribut `x-data` via le filtre `|json`, le framework échappe automatiquement les caractères dangereux (`<`, `>`, `&`, `"`, `'`) dans la sérialisation JSON.

**Attribut `x-html`** : désactivé par défaut. Pour injecter du HTML non-échappé, le développeur doit utiliser `x-html.trusted` explicitement, ce qui documente l'intention. En plus, le framework applique une **sanitisation DOMPurify** sur le contenu de `x-html.trusted` pour supprimer les scripts inline, les event handlers (`onload`, `onerror`, etc.) et les URIs dangereuses (`javascript:`, `data:text/html`).

```html
<!-- Bloqué : x-html sans .trusted est une erreur en dev -->
<div x-html="userContent">Erreur</div>

<!-- Autorisé mais sanitisé : les <script> et event handlers sont supprimés -->
<div x-html.trusted="userContent">Contenu riche</div>

<!-- Non sanitisé (usage exceptionnel, documenté) -->
<div x-html.raw="trustedAdminContent">Contenu admin de confiance</div>
```

**CSP nonces** : le runtime client et ses scripts inline reçoivent automatiquement un nonce CSP unique par requête via `{% framework_scripts %}`. Ce nonce est injecté par le `ContentSecurityPolicyMiddleware` et empêche l'exécution de scripts inline non autorisés.

#### 14.1.3 Protection Clickjacking

Le middleware X-Frame-Options est activé par défaut (DENY). Configurable dans `security.clickjacking`.

#### 14.1.4 Content Security Policy (CSP)

CSP géré via `django-csp` (compatible Django 5.2+). Le nonce est automatiquement injecté dans les scripts inline du runtime. Quand Django intégrera nativement le CSP middleware, MangoFlow basculera automatiquement via la couche `mangoflow.compat`.

#### 14.1.5 CORS

Configuration CORS intégrée pour les routes API, sans package externe :

```python
security=Config.Security(
    cors_origins=['https://myapp.com', 'https://admin.myapp.com'],
    cors_methods=['GET', 'POST', 'PUT', 'DELETE'],
    cors_allow_credentials=True,
)
```

#### 14.1.6 HTTPS

Redirection HTTPS automatique en production, HSTS configurable, cookies sécurisés.

#### 14.1.7 Rate Limiting

Rate limiting intégré pour les actions et les routes API :

```python
@action(rate_limit='10/m')  # 10 appels par minute par utilisateur
@api.get(rate_limit='100/h')  # 100 appels par heure par IP
```

**Backend de stockage des compteurs** :

```python
config = Config(
    security=Config.Security(
        rate_limit=Config.RateLimit(
            backend='cache',           # cache (défaut) | memory | redis
            cache_alias='default',     # Alias du cache Django à utiliser
            key_prefix='rl:',
            # Identification du client
            key_func='user_or_ip',     # user_or_ip (défaut) | ip | user | custom
        ),
    ),
)
```

| Backend | Multi-instance | Persistance | Usage |
|---|---|---|---|
| `memory` | Non (compteurs locaux au process) | Non | Dev uniquement |
| `cache` (défaut) | Oui (si Redis/Memcached) | Dépend du backend cache | Production recommandé |
| `redis` | Oui | Oui | Production haute disponibilité |

**Identification du client** :
- `user_or_ip` (défaut) : utilise l'ID utilisateur si authentifié, sinon l'IP
- `ip` : toujours l'IP (pour les endpoints publics)
- `user` : toujours l'ID utilisateur (erreur 401 si non authentifié)
- `custom` : fonction Python custom via `rate_limit_key_func` dans `app.config.py`

**Headers de réponse** : chaque réponse rate-limitée inclut des headers standards :

```http
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1712345678
Retry-After: 45          # Seulement si 429
```

#### 14.1.8 Protection de la sérialisation

Par défaut, MangoFlow sérialise les modèles en JSON selon une politique **opt-in par champ** pour éviter l'exposition accidentelle de données sensibles :

**Politique par défaut** : si un modèle n'a pas de classe `Serialization` interne, seuls les champs suivants sont exposés :
- `id` (ou clé primaire)
- Les champs de type `CharField`, `TextField`, `IntegerField`, `FloatField`, `BooleanField`, `DateTimeField`, `SlugField`, `URLField`
- **Exclus par défaut** : tout champ contenant `password`, `secret`, `token`, `key`, `hash` dans le nom, ainsi que les `EmailField` (vie privée)

**Opt-in explicite** : pour contrôler précisément les champs exposés :

```python
class User(AbstractUser):
    class Serialization:
        fields = ['id', 'username', 'first_name', 'avatar']  # Whitelist explicite
        # Tout champ non listé est exclu de la sérialisation
```

**Warning à la compilation** : `mango check` émet un warning si un modèle sans `Serialization` est retourné par une route API ou une action, pour encourager le développeur à définir explicitement les champs exposés.

### 14.2 Signing cryptographique

Le module `django.core.signing` est disponible pour signer et vérifier des données (tokens, URLs signées, etc.).

### 14.3 Secret Key

#### 14.3.1 Mécanisme `secret_key='auto'`

Quand `secret_key='auto'` est configuré dans `app.config.py` :

**En développement** :
1. Au premier lancement, le framework génère une clé secrète de 50 caractères aléatoires
2. La clé est stockée dans `.mango/secret_key` à la racine du projet
3. Ce fichier est automatiquement ajouté au `.gitignore` au scaffolding
4. Les lancements suivants réutilisent la même clé (les sessions ne sont pas invalidées)

**En production** :
- Si `secret_key='auto'` est détecté en production (`debug=False`), le framework **refuse de démarrer** et demande de définir `MANGO_SECRET_KEY` en variable d'environnement
- `mango check --deploy` vérifie que la clé n'est pas 'auto'

```bash
# Générer une clé pour la production
mango generate secret_key
# Output: MANGO_SECRET_KEY=django-insecure-abc123...xyz789
```

#### 14.3.2 Avertissements de configuration

La commande `mango check` et le serveur de développement émettent des **warnings visibles** pour les configurations dangereuses :

| Configuration | Warning |
|---|---|
| `allowed_hosts=['*']` en production | `SECURITY WARNING: ALLOWED_HOSTS is set to '*'. This is insecure in production.` |
| `debug=True` avec `MANGO_ENV=production` | `SECURITY WARNING: Debug mode is enabled in production.` |
| `secret_key='auto'` en production | Erreur fatale — le serveur refuse de démarrer |
| `security.csrf=False` | `SECURITY WARNING: CSRF protection is disabled.` |
| `security.ssl_redirect=False` en production | `SECURITY WARNING: HTTPS redirect is disabled in production.` |

### 14.4 Authentification JWT

#### 14.4.1 Configuration

Le support JWT est optionnel et destiné aux routes API stateless (applications mobiles, intégrations tierces). Les pages HTML utilisent les sessions Django classiques.

```python
config = Config(
    auth=Config.Auth(
        jwt=Config.JWT(
            enabled=True,
            algorithm='HS256',            # HS256 | RS256
            access_token_lifetime=300,    # 5 minutes
            refresh_token_lifetime=604800, # 7 jours
            rotate_refresh_tokens=True,   # Nouveau refresh token à chaque refresh
            blacklist_after_rotation=True, # L'ancien refresh token est révoqué
            signing_key=None,             # Défaut: utilise SECRET_KEY. Peut être une clé RSA séparée
        ),
    ),
)
```

#### 14.4.2 Endpoints JWT

| Endpoint | Méthode | Description |
|---|---|---|
| `/api/auth/token` | POST | Obtenir un access + refresh token (email + password) |
| `/api/auth/token/refresh` | POST | Renouveler l'access token avec le refresh token |
| `/api/auth/token/revoke` | POST | Révoquer un refresh token (logout) |
| `/api/auth/token/verify` | POST | Vérifier la validité d'un access token |

#### 14.4.3 Stockage côté client

**Recommandation de sécurité** : les tokens JWT doivent être stockés dans des **cookies httpOnly** plutôt que dans `localStorage` (vulnérable au XSS). MangoFlow configure les cookies automatiquement :

```http
Set-Cookie: mango_access=eyJ...; HttpOnly; Secure; SameSite=Lax; Path=/api/; Max-Age=300
Set-Cookie: mango_refresh=eyJ...; HttpOnly; Secure; SameSite=Strict; Path=/api/auth/token/refresh; Max-Age=604800
```

Le runtime client (`ActionClient`) envoie automatiquement les cookies avec chaque requête API. Le développeur n'a pas à gérer le stockage manuellement.

#### 14.4.4 Révocation et blacklist

Les refresh tokens sont stockés dans un modèle Django (`MangoRefreshToken`) qui permet :
- La révocation individuelle (logout d'un appareil)
- La révocation en masse (logout de toutes les sessions d'un utilisateur)
- Le nettoyage automatique des tokens expirés (tâche périodique)

---

## 15. Middleware

### 15.1 Middlewares intégrés

MangoFlow active par défaut les middlewares Django standard et ajoute des middlewares spécifiques :

| Middleware | Actif par défaut | Description |
|---|---|---|
| SecurityMiddleware | Oui | HTTPS, HSTS, X-Content-Type |
| SessionMiddleware | Oui | Sessions |
| CSRFMiddleware | Oui | Protection CSRF |
| AuthenticationMiddleware | Oui | Identification utilisateur |
| MessageMiddleware | Oui | Messages flash |
| ContentSecurityPolicyMiddleware | Oui | CSP (via django-csp) |
| SPAMiddleware | Oui | Détection SPA, rendu fragment |
| CompressionMiddleware | Oui | GZip/Brotli automatique |
| CORSMiddleware | Si API | CORS pour les routes API |
| RateLimitMiddleware | Si configuré | Limitation de débit |

### 15.2 Middlewares custom

```python
# middleware/analytics.py
from mangoflow import middleware

@middleware
def track_page_view(request, response):
    if not request.is_spa_request and response.status_code == 200:
        PageView.objects.create(
            path=request.path,
            user=request.user if request.user.is_authenticated else None,
        )
    return response
```

### 15.3 Middlewares de route

Les fichiers `__middleware.py` dans les dossiers de pages s'appliquent automatiquement à toutes les routes enfants :

```python
# pages/admin/__middleware.py
from mangoflow import middleware

@middleware
def admin_only(request, response):
    if not request.user.is_staff:
        return redirect('/403')
    return response
```

---

## 16. Caching

### 16.1 Backends supportés

Tous les backends de cache Django sont supportés :

- **memory** : Cache en mémoire (LocMemCache, défaut en dev)
- **redis** : Redis (recommandé en production)
- **memcached** : Memcached (PyMemcacheCache)
- **db** : DatabaseCache
- **file** : FileBasedCache
- **dummy** : DummyCache (pour les tests)

### 16.2 Cache automatique

Le framework met en cache automatiquement :

- Les fragments de composants (cache par props, TTL configurable)
- Les résultats de `{% query %}` (invalidation automatique via les signals Django)
- Les réponses SPA (ETag + Cache-Control pour les fragments HTML)

### 16.3 Cache déclaratif

```django
{% query 'posts' from='blog.Post' cache=300 %}  {# Cache 5 minutes #}

{% component 'sidebar' cache=600 vary_on='user.id' %}  {# Cache par user #}
```

```python
@action(cache=60)  # Cache la réponse 60 secondes
def get_stats(request):
    ...
```

### 16.4 Cache multi-niveaux

MangoFlow implémente un cache à trois niveaux :

- **L1** : Cache navigateur (Cache-Control, ETag)
- **L2** : Cache application (Redis/Memcached)
- **L3** : Cache de base de données (queryset caching)

### 16.5 Debug et visualisation du cache

Le cache chaotique est la frustration #1 des développeurs Next.js (4 couches implicites sans outil de debug). MangoFlow prend l'approche inverse : un cache **explicite et observable**.

#### 16.5.1 Panneau Cache DevTools

En mode dev, le panneau DevTools navigateur inclut un onglet **Cache Inspector** :

- **Vue en temps réel** de toutes les entrées de cache (clé, TTL restant, taille, source)
- **Hit/Miss par requête** : chaque requête HTTP affiche quels caches ont été consultés et le résultat (hit/miss) pour chaque niveau
- **Timeline de cache** : graphique chronologique des hits, misses, invalidations et évictions
- **Invalidation manuelle** : clic droit sur une entrée → "Invalidate" pour tester le comportement

```
┌─ Cache Inspector ─────────────────────────────────────────────────┐
│                                                                    │
│ GET /blog (200, 45ms)                                             │
│  L1 Browser  : MISS (no cache header)                             │
│  L2 Redis    : HIT  key=query:blog.Post:published=True (TTL: 245s)│
│  L3 DB       : SKIP (L2 hit)                                      │
│                                                                    │
│ ┌─ Active Cache Entries (23) ──────────────────────────────────┐  │
│ │ Key                          │ TTL   │ Size  │ Hits │ Source │  │
│ │ query:blog.Post:published    │ 245s  │ 4.2KB │ 12   │ query  │  │
│ │ component:sidebar:user=5     │ 580s  │ 1.1KB │ 8    │ comp   │  │
│ │ action:get_stats             │ 42s   │ 0.3KB │ 3    │ action │  │
│ └──────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

#### 16.5.2 Commande CLI de diagnostic

```bash
# Afficher les statistiques du cache
mango cache stats
┌─────────────────────────────────────────┐
│ Cache Backend: Redis (redis://localhost) │
│ Total entries: 156                       │
│ Memory used: 2.3 MB                      │
│ Hit ratio: 87.3% (last 1h)              │
│ Avg TTL: 234s                            │
│ Top keys by hits:                        │
│   query:blog.Post:published (342 hits)   │
│   component:navbar (298 hits)            │
│   action:get_dashboard_stats (45 hits)   │
└─────────────────────────────────────────┘

# Lister les entrées de cache
mango cache list --pattern='query:*'

# Invalider une entrée ou un pattern
mango cache clear --pattern='query:blog.Post:*'
mango cache clear --all   # Vider tout le cache
```

#### 16.5.3 Logging des opérations de cache

En mode dev, chaque opération de cache est loggée automatiquement :

```
[MangoFlow:Cache] HIT  L2 query:blog.Post:published=True (4.2KB, TTL: 245s)
[MangoFlow:Cache] MISS L2 query:blog.Post:slug=hello → DB query (3ms)
[MangoFlow:Cache] SET  L2 query:blog.Post:slug=hello (1.8KB, TTL: 300s)
[MangoFlow:Cache] INVALIDATE query:blog.Post:* (signal: post_save on Post #42)
```

**Principe** : aucune opération de cache n'est invisible. Le développeur sait toujours pourquoi une donnée est fraîche ou périmée.

---

## 17. Internationalisation et Localisation

### 17.1 i18n dans les templates

Le système i18n de Django est entièrement intégré, avec les tags de traduction accessibles sans `{% load i18n %}` :

```django
{% trans 'Bienvenue' %}
{% blocktrans with name=user.name %}Bonjour {{ name }}{% endblocktrans %}
{% trans 'items' count items|length %}
```

### 17.2 i18n dans les actions

```python
from django.utils.translation import gettext as _

@action
def create_post(request, title: str):
    toast(request, _('Article créé avec succès !'))
```

### 17.3 Routes localisées

Les URLs peuvent être préfixées par la langue automatiquement :

```python
# /fr/blog, /en/blog, /wo/blog
config = Config(
    i18n=Config.I18n(
        url_prefix=True,
        languages=['fr', 'en', 'wo'],
    ),
)
```

### 17.4 Fuseaux horaires

Le support des fuseaux horaires Django est actif par défaut. Le framework détecte automatiquement le fuseau horaire du navigateur et ajuste l'affichage côté client.

### 17.5 Formatage localisé

Les nombres, dates, devises et unités sont formatés selon la locale de l'utilisateur :

- `{{ price|currency:'XOF' }}` → 1 500 FCFA
- `{{ date|date:'LONG_DATE_FORMAT' }}` → 5 avril 2026
- `{{ number|intcomma }}` → 1 000 000

---

## 18. Fichiers Statiques et Assets

### 18.1 Gestion automatique

Le build system Vite gère automatiquement :

- Le bundling et la minification du CSS et du JavaScript
- Le code splitting par route (chaque page ne charge que ce dont elle a besoin)
- Le tree-shaking (suppression du code mort)
- Le hashing des noms de fichiers pour le cache busting
- La compression Brotli/GZip des assets
- L'optimisation automatique des images (WebP, AVIF)

### 18.2 CSS

Trois options CSS au scaffolding :

- **Tailwind CSS (défaut)** : Intégré avec purge automatique. Les classes sont disponibles dans les templates et les composants.
- **Vanilla CSS** : CSS pur avec support des CSS variables, nesting, et cascade layers.
- **Sass/SCSS** : Compilation Sass via Vite avec import automatique des variables globales.

### 18.3 Styles scopés

Les composants supportent les styles scopés (isolés au composant) via le tag `{% style scoped %}`. Le framework génère automatiquement des sélecteurs uniques pour éviter les conflits.

#### 18.3.1 Mécanisme technique

MangoFlow utilise une approche par **attribut data unique** (similaire à Vue.js scoped styles) plutôt que Shadow DOM. Ce choix est motivé par :
- **Compatibilité** : les styles Tailwind, les CSS variables et les sélecteurs tiers fonctionnent normalement
- **Héritage** : les styles globaux (reset, typographie) s'appliquent toujours à l'intérieur des composants
- **DevTools** : les styles scopés sont inspectables normalement dans le navigateur

**Pipeline de scoping** :

1. À la compilation, chaque composant reçoit un identifiant unique dérivé de son chemin (ex : `card` → `data-m-card`, `ui/dropdown` → `data-m-ui-dropdown`)
2. L'attribut `data-m-<id>` est ajouté au nœud racine du composant dans le HTML rendu
3. Chaque sélecteur CSS dans `{% style scoped %}` est automatiquement préfixé avec `[data-m-<id>]`

```html
<!-- Source développeur -->
{% style scoped %}
    .card { border-radius: 12px; }
    .card:hover { transform: translateY(-2px); }
    .card--primary { border-left: 4px solid var(--color-primary); }
{% endstyle %}

<div class="card card--{{ variant }}">...</div>
```

```html
<!-- HTML et CSS générés -->
<style>
    [data-m-card] .card { border-radius: 12px; }
    [data-m-card] .card:hover { transform: translateY(-2px); }
    [data-m-card] .card--primary { border-left: 4px solid var(--color-primary); }
</style>

<div data-m-card class="card card--default">...</div>
```

**Sélecteur `:deep()`** : pour cibler des éléments à l'intérieur de composants enfants (traverser le scope), utiliser `:deep()` :

```css
{% style scoped %}
    /* Ne cible que les .title dans CE composant */
    .title { font-size: 1.5rem; }

    /* Cible les .title dans les composants enfants aussi */
    :deep(.title) { color: red; }
{% endstyle %}
```

`:deep(.title)` est compilé en `.title` sans préfixe de scope, ce qui le rend global à l'intérieur du composant.

**Avantages et limites** :

| Avantage | Détail |
|---|---|
| Pas de Shadow DOM | Les styles globaux, Tailwind, CSS variables fonctionnent |
| Isolation fiable | Les conflits de noms de classes entre composants sont éliminés |
| Compatible SSR | L'attribut data est rendu côté serveur, pas de flash de contenu non-stylé |
| DevTools friendly | Les sélecteurs restent lisibles dans l'inspecteur navigateur |

| Limite | Détail |
|---|---|
| Spécificité augmentée | `[data-m-card] .card` a une spécificité plus haute que `.card` seul — peut compliquer les overrides |
| Pas d'isolation complète | Les sélecteurs globaux (ex : `* { }`, `body { }`) traversent le scope |
| Sélecteurs d'éléments | `{% style scoped %} h1 { } {% endstyle %}` cible tous les `h1` du composant, pas seulement le premier |

### 18.4 CDN en production

En production, les assets sont automatiquement servis depuis un CDN si configuré :

```python
config = Config(
    static=Config.Static(
        cdn='https://cdn.myapp.com',
    ),
)
```

### 18.5 Collectstatic

La commande `mango build` intègre `collectstatic` automatiquement. Les fichiers sont collectés dans un dossier `dist/` prêt pour le déploiement.

---

## 19. Uploads de Fichiers et Stockage

### 19.1 Backends de stockage

| Backend | Configuration | Cas d'usage |
|---|---|---|
| local | `storage='local'` | Développement, petits projets |
| s3 | `storage='s3', bucket='my-bucket'` | Production AWS |
| gcs | `storage='gcs', bucket='my-bucket'` | Production Google Cloud |
| azure | `storage='azure', container='my-container'` | Production Azure |
| r2 | `storage='r2', bucket='my-bucket'` | Cloudflare R2 |

### 19.2 Upload progressif

Le runtime client gère les uploads avec barre de progression, chunked upload pour les gros fichiers, et résumé automatique en cas d'interruption.

### 19.3 Traitement d'images

Redimensionnement, crop et optimisation automatiques des images uploadées :

```python
class Post(models.Model):
    cover = models.ImageField(
        upload_to='covers/',
        # MangoFlow: processing automatique
        processors=[
            ResizeToFit(width=1200),
            OptimizeWebP(quality=85),
            GenerateThumbnail(width=300, name='cover_thumb'),
        ]
    )
```

#### 19.3.1 Mécanisme technique

L'attribut `processors` n'est **pas** un paramètre natif de `ImageField` Django. MangoFlow fournit un champ custom `mangoflow.fields.ProcessedImageField` qui étend `ImageField` :

```python
from mangoflow.fields import ProcessedImageField, ResizeToFit, OptimizeWebP, GenerateThumbnail

class Post(models.Model):
    cover = ProcessedImageField(
        upload_to='covers/',
        processors=[
            ResizeToFit(width=1200),
            OptimizeWebP(quality=85),
            GenerateThumbnail(width=300, name='cover_thumb'),
        ]
    )
```

**Pipeline de traitement** : les processeurs sont exécutés séquentiellement via un signal `post_save` sur le modèle, **après** que le fichier original a été sauvegardé sur le backend de stockage :

1. Le fichier original est sauvegardé normalement par Django (`covers/photo.jpg`)
2. Le signal `post_save` déclenche le pipeline de processeurs
3. Chaque processeur reçoit l'image en entrée et produit une sortie :
   - `ResizeToFit(width=1200)` → redimensionne l'original en place (`covers/photo.jpg`)
   - `OptimizeWebP(quality=85)` → crée une version WebP (`covers/photo.webp`)
   - `GenerateThumbnail(width=300, name='cover_thumb')` → crée une miniature (`covers/photo_thumb.jpg`) et ajoute un attribut `cover_thumb` sur l'instance du modèle
4. Les variantes sont accessibles dans les templates : `{{ post.cover.url }}`, `{{ post.cover_thumb.url }}`

**Pour les fichiers volumineux**, le traitement est délégué à une tâche asynchrone (Section 32) pour ne pas bloquer la requête HTTP. Le template affiche un placeholder pendant le traitement.

#### 19.3.2 Processeurs disponibles

| Processeur | Description | Paramètres |
|---|---|---|
| `ResizeToFit(width, height)` | Redimensionne en conservant le ratio | `width`, `height` (un seul suffit) |
| `ResizeToFill(width, height)` | Redimensionne et crop pour remplir les dimensions exactes | `width`, `height`, `anchor='center'` |
| `OptimizeWebP(quality)` | Crée une variante WebP optimisée | `quality` (1-100, défaut 85) |
| `OptimizeAVIF(quality)` | Crée une variante AVIF | `quality` (1-100, défaut 80) |
| `GenerateThumbnail(width, name)` | Génère une miniature | `width`, `height`, `name` (attribut d'accès) |
| `StripMetadata()` | Supprime les métadonnées EXIF (vie privée) | — |
| `Watermark(image, position)` | Applique un watermark | `image` (chemin), `position`, `opacity` |

#### 19.3.3 Dépendances

Le traitement d'images repose sur **Pillow** (dépendance obligatoire de MangoFlow, installée automatiquement). Pour les formats WebP et AVIF, les librairies système suivantes sont recommandées :

| Format | Dépendance système | Fallback |
|---|---|---|
| JPEG, PNG, GIF | Pillow (inclus) | — |
| WebP | libwebp (recommandé) | Pillow avec support WebP compilé |
| AVIF | libavif + pillow-avif-plugin | Ignoré si non disponible (warning en dev) |

Le framework vérifie la disponibilité des dépendances au démarrage (`mango check`) et émet des warnings si un processeur est configuré mais sa dépendance manquante.

---

## 20. Temps Réel (WebSocket)

### 20.1 Architecture

Le temps réel est construit sur Django Channels. Le framework abstrait la complexité des consumers et du routage.

### 20.2 Channels déclaratifs

```python
# channels.py (ou dans actions/ avec @action(realtime=True))
from mangoflow import channel

@channel('chat/{room_id}')
def chat_room(request, room_id: str):
    # Autorisé à rejoindre le channel ?
    return request.user.is_member_of(room_id)

@channel.on('message')
def on_message(request, room_id: str, content: str):
    message = Message.objects.create(
        room_id=room_id, author=request.user, content=content
    )
    return {'message': message}  # Broadcast à tous
```

### 20.3 Live Queries

Les `{% live_query %}` dans les templates s'abonnent automatiquement aux changements :

```html
{% live_query 'messages' from='chat.Message' filter='room_id=url.room_id' order='-created_at' %}
{% for msg in messages %}
    <div>{{ msg.author.name }}: {{ msg.content }}</div>
{% endfor %}
```

Quand un nouveau Message est créé, le framework détecte le changement via les signals Django `post_save` et envoie le fragment HTML mis à jour via WebSocket au client.

#### 20.3.0 Autorisation des abonnements live query

Quand un client se connecte à une live query via WebSocket, le framework vérifie son autorisation :

1. **Guards de la page** : les guards de la route contenant le `{% live_query %}` sont réévalués à la connexion WebSocket (même logique que pour les requêtes HTTP)
2. **Filtre par utilisateur** : si la live query contient `filter='user=request.user'`, seuls les changements de l'utilisateur connecté sont envoyés
3. **Autorisation du channel** : si un `@channel` est défini (Section 20.2), sa fonction d'autorisation est appelée

```python
# Si la live query est dans pages/dashboard/index.html qui a un __guard.py require_auth,
# alors seuls les utilisateurs authentifiés reçoivent les mises à jour WebSocket.
# Les utilisateurs non authentifiés ne peuvent pas s'abonner.
```

**Règle de sécurité** : une live query ne peut jamais envoyer des données que l'utilisateur ne pourrait pas voir via une requête HTTP classique. Les mêmes guards, permissions et filtres `query_hidden_fields` (Section 8.3.4) s'appliquent.

#### 20.3.1 Mécanisme de détection des changements

Le système de live queries repose sur les **signals Django** (`post_save`, `post_delete`, `m2m_changed`) pour détecter les modifications sur les modèles observés. Quand un signal est déclenché :

1. Le framework identifie toutes les live queries actives qui observent le modèle modifié
2. Pour chaque live query, il réévalue le filtre avec l'instance modifiée pour déterminer si elle correspond
3. Si oui, le fragment HTML du bloc est re-rendu côté serveur et envoyé au client via WebSocket
4. Le client effectue un morphing DOM du fragment reçu

**Limites connues de la détection par signals** :

| Opération | Signal déclenché ? | Solution |
|---|---|---|
| `Model.objects.create()` | Oui (`post_save`) | Détection automatique |
| `instance.save()` | Oui (`post_save`) | Détection automatique |
| `instance.delete()` | Oui (`post_delete`) | Détection automatique |
| `QuerySet.update()` | **Non** | Utiliser `mangoflow.db.update()` (wrapper qui émet le signal) |
| `QuerySet.bulk_create()` | **Non** | Utiliser `mangoflow.db.bulk_create()` (wrapper) |
| `QuerySet.bulk_update()` | **Non** | Utiliser `mangoflow.db.bulk_update()` (wrapper) |
| Raw SQL | **Non** | Appeler `invalidate_live_queries('Model')` manuellement |
| Modification externe (autre process, migration) | **Non** | Polling de fallback (voir ci-dessous) |

**Wrappers ORM MangoFlow** :

```python
from mangoflow.db import update, bulk_create

# Au lieu de Post.objects.filter(...).update(published=True)
update(Post.objects.filter(published=False), published=True)
# Émet les signals post_save pour chaque instance affectée et notifie les live queries

# Au lieu de Post.objects.bulk_create([...])
bulk_create(Post, [Post(title='A'), Post(title='B')])
```

**Polling de fallback** : pour les cas où les signals ne couvrent pas les modifications (processus externes, migrations), un polling de fallback peut être activé :

```python
# app.config.py
config = Config(
    realtime=Config.Realtime(
        live_query_poll_interval=30,  # Réévalue les live queries toutes les 30s (0 = désactivé)
    ),
)
```

#### 20.3.2 Évaluation des filtres sur les live queries

Quand un signal `post_save` est déclenché pour un modèle observé, le framework doit déterminer quelles live queries sont affectées. Deux stratégies sont utilisées selon le contexte :

**Évaluation rapide (filtre simple)** : pour les filtres sur des champs simples (`filter='room_id=url.room_id'`), le framework compare directement les champs de l'instance modifiée avec les paramètres du filtre. Pas de requête DB supplémentaire.

**Réévaluation du queryset (filtre complexe)** : pour les filtres avec des annotations, des lookups avancés ou des relations, le framework exécute la requête ORM complète pour vérifier si l'instance modifiée correspond. Pour limiter l'impact sur les performances, cette réévaluation est :
- **Debounced** : si plusieurs modifications arrivent en rafale (< 100ms), une seule réévaluation est effectuée
- **Cached** : le résultat est mis en cache pendant 1 seconde pour éviter les réévaluations redondantes

#### 20.3.3 Déconnexion et reconnexion WebSocket

Le `LiveSocket` du runtime client gère la reconnexion automatique avec backoff exponentiel :

| Tentative | Délai avant retry |
|---|---|
| 1ère | 1 seconde |
| 2ème | 2 secondes |
| 3ème | 4 secondes |
| 4ème+ | 8 secondes (plafonné) |

**Rattrapage des événements manqués** : à la reconnexion, le client envoie le timestamp de son dernier événement reçu. Le serveur rejoue tous les événements manqués depuis ce timestamp (stockés dans un buffer Redis avec une rétention de 5 minutes). Si le délai de déconnexion dépasse la rétention du buffer, le serveur envoie un snapshot complet (état actuel de toutes les live queries du client).

**Indicateur de connexion** : le runtime expose un état de connexion accessible dans les templates :

```html
<div x-data x-show="!$store._ws.connected" class="offline-banner">
    Connexion perdue, reconnexion en cours...
</div>
```

#### 20.3.4 Limites d'échelle

| Paramètre | Limite par défaut | Configurable |
|---|---|---|
| Live queries par client | 20 | `realtime.max_live_queries_per_client` |
| Clients par channel | 10 000 | `realtime.max_clients_per_channel` |
| Fréquence de mise à jour max par live query | 10/s (debounced) | `realtime.max_update_rate` |
| Taille max d'un fragment HTML envoyé | 256 KB | `realtime.max_fragment_size` |
| Rétention du buffer de replay | 5 minutes | `realtime.replay_buffer_ttl` |

Au-delà de ces limites, le framework émet des warnings dans les logs et dégrade gracieusement (les mises à jour les plus anciennes sont droppées, les clients excédentaires reçoivent un polling au lieu du push).

### 20.4 Présence

Le framework fournit un système de présence intégré pour savoir qui est connecté :

```html
{% live_presence channel='chat/room-1' as='users' %}
{% for u in users %}
    <span class="online">{{ u.name }}</span>
{% endfor %}
```

---

## 21. Administration

### 21.1 Admin Django natif

L'admin Django est accessible sans modification à l'URL `/admin/`. Toutes les fonctionnalités sont disponibles :

- Enregistrement des modèles via `admin.py` (auto-découvert dans `models/`)
- ModelAdmin, StackedInline, TabularInline
- Actions admin (batch operations)
- Filtres, recherche, ordering
- Permissions granulaires
- Admin documentation generator

### 21.2 Admin étendu

MangoFlow ajoute des améliorations optionnelles à l'admin :

- Thème moderne responsive (remplaçant le thème Django par défaut)
- Dashboard avec widgets configurables (statistiques, graphiques, activité récente)
- Actions inline avec confirmation
- Import/Export CSV/Excel intégré
- Audit log (qui a modifié quoi, quand)

### 21.3 Configuration et emplacement du code admin

Le code admin peut être placé à **deux emplacements**, au choix du développeur :

**Option 1 — Fichier `admin.py` dédié (recommandé pour les gros projets)** :

```python
# admin/blog.py  (ou admin.py à la racine)
from django.contrib import admin
from models.blog import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'published', 'created_at']
    list_filter = ['published', 'created_at']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
```

**Option 2 — Co-localisé avec le modèle (pratique pour les petits projets)** :

```python
# models/blog.py
from django.db import models
from django.contrib import admin

class Post(models.Model):
    title = models.CharField(max_length=200)
    # ...

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'published', 'created_at']
```

**Auto-découverte** : le framework scanne automatiquement les fichiers `admin.py` et `admin/*.py` à la racine du projet, ainsi que les décorateurs `@admin.register` dans les fichiers `models/`. L'arborescence standard accepte un dossier `admin/` optionnel :

```
myapp/
├── admin/              # Optionnel — fichiers admin dédiés
│   ├── blog.py
│   └── shop.py
├── models/
│   ├── blog.py         # Peut contenir @admin.register en plus du modèle
│   └── shop.py
```

---

## 22. Tests

### 22.1 Framework de tests

MangoFlow utilise pytest comme runner de tests par défaut (avec support du TestCase Django) et Playwright pour les tests end-to-end.

### 22.2 Tests unitaires

```python
# tests/test_models.py
import pytest
from models.blog import Post

@pytest.mark.django_db
def test_create_post(user):
    post = Post.objects.create(title='Test', content='Hello', author=user)
    assert post.slug == 'test'
    assert post.published is False
```

### 22.3 Tests d'actions

```python
# tests/test_actions.py
from mangoflow.test import ActionTestCase

class TestBlogActions(ActionTestCase):
    def test_create_post(self, auth_client):
        result = auth_client.action('blog.create_post', title='Test', content='Hello')
        assert result.status == 'redirect'
        assert Post.objects.count() == 1

    def test_toggle_like(self, auth_client, post):
        result = auth_client.action('blog.toggle_like', post_id=post.id)
        assert result.data['liked'] is True
        assert result.data['count'] == 1
```

### 22.4 Tests de composants

```python
# tests/test_components.py
from mangoflow.test import render_component

def test_card_component():
    html = render_component('ui/card', title='Hello', variant='primary')
    assert 'Hello' in html
    assert 'card--primary' in html
```

### 22.5 Tests end-to-end

```python
# tests/e2e/test_blog.py
from mangoflow.test import E2ETestCase

class TestBlogE2E(E2ETestCase):
    def test_create_and_view_post(self, page):
        page.goto('/login')
        page.fill('[name=email]', 'test@example.com')
        page.fill('[name=password]', 'password')
        page.click('button[type=submit]')
        page.goto('/blog/new')
        page.fill('[name=title]', 'E2E Test Post')
        page.fill('[name=content]', 'This is a test')
        page.click('button[type=submit]')
        assert page.url.endswith('/blog/e2e-test-post')
        assert page.text_content('h1') == 'E2E Test Post'
```

### 22.6 Fixtures et factories

MangoFlow intègre pytest-django et fournit des fixtures automatiques :

- **user** : un utilisateur de test authentifié
- **client** : le client de test Django
- **auth_client** : un client ActionTestCase authentifié
- **live_server** : serveur de test pour les tests E2E
- **page** : instance Playwright pour les tests E2E

### 22.7 Couverture de code

La commande `mango test --coverage` génère un rapport de couverture HTML :

```bash
mango test --coverage --min-coverage=80
```

### 22.8 Tests de réactivité (sans Playwright)

Pour tester le comportement des attributs `x-*` sans lancer un navigateur complet (Playwright), MangoFlow fournit un **test client léger** basé sur jsdom qui simule le runtime dans un environnement Node.js :

```python
# tests/test_reactive.py
from mangoflow.test import ReactiveTestCase

class TestSearchComponent(ReactiveTestCase):

    def test_toggle_visibility(self):
        """Teste x-show et @click."""
        dom = self.render_component('ui/dropdown', title='Menu')
        # État initial
        assert dom.query('.dropdown-content').is_hidden  # x-show="open" avec open=false

        # Simule un clic
        dom.click('.dropdown-trigger')
        assert dom.query('.dropdown-content').is_visible  # open=true après clic

        # Re-clic
        dom.click('.dropdown-trigger')
        assert dom.query('.dropdown-content').is_hidden

    def test_x_model_binding(self):
        """Teste le two-way binding x-model."""
        dom = self.render_html('''
            <div x-data="{ search: '' }">
                <input x-model="search" />
                <span x-text="search"></span>
            </div>
        ''')

        dom.input('input', 'hello')
        assert dom.text('span') == 'hello'

    def test_x_for_rendering(self):
        """Teste le rendu de boucle côté client."""
        dom = self.render_html('''
            <div x-data="{ items: ['a', 'b', 'c'] }">
                <ul>
                    <template x-for="item in items">
                        <li x-text="item"></li>
                    </template>
                </ul>
            </div>
        ''')

        assert dom.query_all('li') == ['a', 'b', 'c']

    def test_store_interaction(self):
        """Teste l'interaction avec un store."""
        dom = self.render_html('''
            <div x-store="cart">
                <span class="count" x-text="$store.cart.count">0</span>
            </div>
        ''', stores={'cart': {'items': [{'quantity': 2}, {'quantity': 3}]}})

        assert dom.text('.count') == '5'
```

**API du `ReactiveTestCase`** :

| Méthode | Description |
|---|---|
| `render_html(html, stores={})` | Rend un fragment HTML avec le runtime MangoFlow dans jsdom |
| `render_component(name, **props)` | Rend un composant avec ses props |
| `dom.query(selector)` | Sélectionne un élément (retourne un `DOMElement` avec `.text`, `.is_visible`, `.is_hidden`, `.attrs`) |
| `dom.query_all(selector)` | Sélectionne tous les éléments, retourne la liste des textes |
| `dom.click(selector)` | Simule un clic |
| `dom.input(selector, value)` | Simule une saisie dans un champ |
| `dom.text(selector)` | Retourne le contenu textuel d'un élément |
| `dom.attr(selector, name)` | Retourne la valeur d'un attribut |

**Prérequis** : Node.js doit être installé (déjà requis pour Vite). Le test client utilise jsdom en sous-processus — pas de navigateur à lancer.

**Quand utiliser quoi** :

| Niveau de test | Outil | Quand |
|---|---|---|
| **Unit Python** | pytest + `ActionTestCase` | Logique métier, actions, modèles |
| **Réactivité** | pytest + `ReactiveTestCase` | Comportement `x-*`, stores, composants interactifs |
| **End-to-end** | pytest + Playwright | Flux utilisateur complets, navigation SPA, formulaires |

---

## 23. Logging

### 23.1 Configuration

MangoFlow configure automatiquement le logging Python/Django avec un format lisible en développement (Rich) et structuré en production (JSON) :

```python
config = Config(
    logging=Config.Logging(
        level='DEBUG',
        format='rich',   # rich | json | simple
        file='logs/app.log',  # Optionnel
        loggers={
            'django.db': 'WARNING',  # Réduire le bruit SQL
            'mangoflow': 'DEBUG',
        },
    ),
)
```

### 23.2 Logging dans le code

```python
from mangoflow import logger

logger.info('Article créé', extra={'post_id': post.id, 'author': request.user.email})
logger.warning('Tentative d\'accès non autorisé', extra={'path': request.path})
logger.error('Erreur de paiement', exc_info=True)
```

### 23.3 Request logging

En mode développement, chaque requête est loggée avec la méthode, l'URL, le status code, le temps de réponse et les queries SQL exécutées.

### 23.4 Monitoring et métriques intégrées

MangoFlow fournit un système de métriques intégré — un différenciateur clé face à Next.js qui ne fournit aucun outil de monitoring natif.

#### 23.4.1 Configuration

```python
config = Config(
    monitoring=Config.Monitoring(
        enabled=True,                 # Défaut: True en production
        endpoint='/_mango/metrics',   # Endpoint Prometheus-compatible
        auth_token='metrics-secret',  # Protection de l'endpoint
        collect=[
            'requests',               # Requêtes/s, temps de réponse, status codes
            'database',               # Queries/requête, temps DB, connexions actives
            'cache',                   # Hit/miss ratio, taille du cache, évictions
            'memory',                  # Usage mémoire RSS, heap, GC
            'actions',                 # Appels d'actions, temps d'exécution, erreurs
            'websocket',              # Connexions actives, messages/s
            'tasks',                   # Tâches en attente, en cours, échouées
        ],
    ),
)
```

#### 23.4.2 Métriques collectées

| Catégorie | Métrique | Type | Description |
|---|---|---|---|
| **Requêtes** | `mango_http_requests_total` | Counter | Nombre total de requêtes par méthode, route, status |
| | `mango_http_request_duration_seconds` | Histogram | Temps de réponse (P50, P95, P99) |
| | `mango_http_requests_in_progress` | Gauge | Requêtes en cours de traitement |
| | `mango_spa_navigations_total` | Counter | Navigations SPA (fragments) |
| **Base de données** | `mango_db_queries_total` | Counter | Nombre de queries SQL |
| | `mango_db_query_duration_seconds` | Histogram | Temps d'exécution des queries |
| | `mango_db_connections_active` | Gauge | Connexions DB actives dans le pool |
| | `mango_db_queries_per_request` | Histogram | Nombre de queries par requête HTTP |
| **Cache** | `mango_cache_hits_total` | Counter | Hits du cache |
| | `mango_cache_misses_total` | Counter | Misses du cache |
| | `mango_cache_hit_ratio` | Gauge | Ratio hits / (hits + misses) |
| **Mémoire** | `mango_process_memory_rss_bytes` | Gauge | Mémoire RSS du processus |
| | `mango_process_memory_heap_bytes` | Gauge | Mémoire heap Python |
| **Actions** | `mango_action_calls_total` | Counter | Appels par action |
| | `mango_action_duration_seconds` | Histogram | Temps d'exécution par action |
| | `mango_action_errors_total` | Counter | Erreurs par action |
| **WebSocket** | `mango_ws_connections_active` | Gauge | Connexions WebSocket actives |
| | `mango_ws_messages_total` | Counter | Messages envoyés/reçus |
| **Tâches** | `mango_tasks_pending` | Gauge | Tâches en attente |
| | `mango_tasks_completed_total` | Counter | Tâches terminées |
| | `mango_tasks_failed_total` | Counter | Tâches échouées |

#### 23.4.3 Endpoint Prometheus

L'endpoint `/_mango/metrics` expose les métriques au format **OpenMetrics / Prometheus** standard, compatible avec Grafana, Datadog, New Relic et tout système de monitoring Prometheus-compatible :

```bash
curl -H "Authorization: Bearer metrics-secret" https://myapp.com/_mango/metrics
```

#### 23.4.4 Dashboard intégré en développement

En mode dev, un **panneau Metrics** est ajouté aux DevTools navigateur avec :
- Graphiques temps réel des requêtes, temps de réponse et queries SQL
- Alertes visuelles quand le nombre de queries par requête dépasse un seuil (N+1 détection)
- Usage mémoire du processus Django
- État du cache (hit ratio en temps réel)

#### 23.4.5 Alertes

```python
config = Config(
    monitoring=Config.Monitoring(
        alerts=[
            Config.Alert(metric='mango_db_queries_per_request', threshold=20, action='log'),  # Warning si > 20 queries
            Config.Alert(metric='mango_http_request_duration_seconds', threshold=2.0, action='log'),  # Warning si > 2s
            Config.Alert(metric='mango_cache_hit_ratio', threshold=0.5, below=True, action='log'),  # Warning si < 50%
        ],
    ),
)
```

---

## 24. Signals

### 24.1 Signals Django

Tous les signals Django sont disponibles (`pre_save`, `post_save`, `pre_delete`, `post_delete`, `m2m_changed`, `request_started`, `request_finished`, etc.) et auto-découverts dans le dossier `signals/` :

```python
# signals/blog.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from models.blog import Post

@receiver(post_save, sender=Post)
def on_post_published(sender, instance, created, **kwargs):
    if instance.published and created:
        # Envoyer une notification, mettre à jour le cache, etc.
        notify_subscribers(instance)
```

### 24.2 Signals MangoFlow

Le framework ajoute des signals spécifiques :

- **spa_navigate** : Déclenché lors d'une navigation SPA
- **action_called** : Déclenché avant/après l'exécution d'une action
- **store_updated** : Déclenché quand un store est modifié
- **client_connected / client_disconnected** : WebSocket

---

## 25. Email

### 25.1 Configuration

Le backend email Django est configuré via `app.config.py` :

| Backend | Usage |
|---|---|
| smtp | Production (serveur SMTP réel) |
| console | Développement (affiche dans le terminal) |
| file | Sauvegarde les emails dans un dossier |
| memory | Tests (emails en mémoire) |

### 25.2 Templates email

Les templates email sont dans `templates/emails/` et supportent le HTML + texte brut :

```python
# Envoi depuis une action
from mangoflow import email

@action
def invite_user(request, email_addr: str):
    email.send(
        template='emails/invite',
        to=email_addr,
        context={'inviter': request.user, 'link': generate_invite_link()},
        subject='Vous êtes invité !',
    )
```

### 25.3 Emails transactionnels

Le framework fournit des templates pré-construits pour les emails courants : bienvenue, vérification d'email, réinitialisation de mot de passe, notification. Tous sont personnalisables.

---

## 26. Pagination

### 26.1 Pagination déclarative

La pagination est intégrée dans le système de templates :

```html
{% query 'posts' from='blog.Post' filter='published=True' %}

{% for post in posts %}
    {% component 'post_card' post=post %}
{% endfor %}

{% paginate posts per_page=10 style='numbered' %}
```

### 26.2 Styles de pagination

- **numbered** : 1 2 3 ... 10 (défaut)
- **simple** : Précédent / Suivant
- **infinite** : Chargement infini (intersection observer)
- **load_more** : Bouton « Charger plus »

### 26.3 Pagination API

Pour les routes API, la pagination est standardisée :

```python
@api.get
def list_posts(request, page: int = 1):
    return api.paginate(Post.objects.all(), page=page, per_page=20)
    # { data: [...], meta: { page: 1, per_page: 20, total: 150, pages: 8 } }
```

---

## 27. Sérialisation

### 27.1 Sérialisation automatique

Les modèles Django sont automatiquement sérialisables en JSON pour les actions et les routes API. Le framework utilise les type hints et les champs du modèle pour générer le schema :

```python
# Le modèle Post est automatiquement sérialisable :
# { id, title, slug, content, excerpt, published, created_at, author: { id, name, email } }
```

### 27.2 Contrôle de la sérialisation

```python
# models/blog.py
class Post(models.Model):
    class Serialization:
        fields = ['id', 'title', 'slug', 'excerpt', 'published', 'created_at']
        relations = {'author': ['id', 'name']}
        computed = ['like_count', 'reading_time']
        exclude_fields = ['content']  # Exclure les champs lourds par défaut
```

### 27.3 Fixtures Django

Le framework supporte les fixtures Django (JSON, YAML, XML) pour l'import/export de données via `mango db seed` et `mango db dump`.

---

## 28. Messages et Notifications

### 28.1 Messages Flash

Le framework Messages de Django est intégré avec un rendu SPA automatique. Les messages sont affichés comme des toasts non intrusifs :

```python
# Dans les actions
from mangoflow import toast

toast(request, 'Article créé !', type='success')  # success | error | warning | info
toast(request, 'Erreur de validation', type='error', duration=5000)
```

### 28.2 Notifications temps réel

Pour les notifications persistantes envoyées via WebSocket :

```python
from mangoflow import notify

notify(user, 'Nouveau commentaire sur votre article', type='info', link='/blog/my-post')
```

---

## 29. Syndication, Sitemaps et SEO

### 29.1 Flux RSS/Atom

Le framework de syndication Django est accessible via le décorateur `@feed` qui encapsule `django.contrib.syndication.views.Feed` :

```python
# pages/api/feed.py
from mangoflow import feed

@feed(title='Mon Blog', link='/blog')
def blog_feed():
    """Génère un flux RSS/Atom à /api/feed"""
    return Post.objects.filter(published=True).order_by('-created_at')[:20]
```

**Paramètres du décorateur `@feed`** :

| Paramètre | Type | Description |
|---|---|---|
| `title` | `str` | Titre du flux |
| `link` | `str` | URL du site associé |
| `description` | `str` (optionnel) | Description du flux |
| `format` | `'rss'` \| `'atom'` (défaut: `'rss'`) | Format de sortie |
| `item_title` | `str` (défaut: `'title'`) | Attribut du modèle pour le titre de chaque élément |
| `item_description` | `str` (défaut: `'excerpt'` ou `'content'`) | Attribut pour la description |
| `item_link` | `str` (optionnel) | Attribut ou expression pour le lien (`'get_absolute_url'`) |
| `item_pubdate` | `str` (défaut: `'created_at'`) | Attribut pour la date de publication |

**Mapping interne** : le décorateur génère une sous-classe de `django.contrib.syndication.views.Feed` et l'enregistre comme vue sur la route correspondante. Le QuerySet retourné par la fonction décorée est utilisé comme `items()`.

```python
# Exemple avancé avec personnalisation complète
@feed(
    title='Actualités Tech',
    link='/news',
    description='Les dernières actualités technologiques',
    format='atom',
    item_title='headline',
    item_description='summary',
    item_link='get_absolute_url',
    item_pubdate='published_at',
)
def tech_news_feed():
    return Article.objects.filter(category='tech', published=True)[:50]
```

### 29.2 Sitemaps

Génération automatique du `sitemap.xml` depuis les routes et les modèles :

```python
# app.config.py
config = Config(
    seo=Config.SEO(
        sitemap=True,  # Génère automatiquement /sitemap.xml
        robots=True,   # Génère automatiquement /robots.txt
        models_sitemap=['blog.Post', 'pages.Page'],  # Modèles à inclure
    ),
)
```

### 29.3 SEO

Le tag `{% seo %}` gère les balises meta, Open Graph et Twitter Card :

```django
{% seo
    title=post.title
    description=post.excerpt
    image=post.cover_image.url
    type='article'
    canonical='/blog/'|add:post.slug
%}
```

---

## 30. Content Types et Autres Contrib

### 30.1 Content Types

Le framework `django.contrib.contenttypes` est activé par défaut pour les relations génériques :

```python
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType

class Comment(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    text = models.TextField()
```

### 30.2 Flatpages

Le framework Flatpages de Django est intégré pour les pages statiques gérées depuis l'admin (mentions légales, CGU, etc.).

### 30.3 Redirects

Le framework Redirects de Django est activé pour gérer les redirections d'URL depuis l'admin.

### 30.4 Sites Framework

Le framework Sites de Django est disponible pour les applications multi-domaines.

### 30.5 Conditional Content Processing

Les en-têtes ETag et Last-Modified sont gérés automatiquement pour le cache HTTP.

### 30.6 Data Validators

Tous les validators Django sont disponibles (RegexValidator, URLValidator, EmailValidator, etc.) et peuvent être utilisés dans les modèles, les formulaires et les actions. Les validators custom sont définis dans le dossier `validators/`.

---

## 31. Framework Géographique

### 31.1 GeoDjango

GeoDjango est activable via la configuration :

```python
config = Config(
    geo=Config.Geo(
        enabled=True,
        srid=4326,  # WGS84 par défaut
    ),
)
```

### 31.2 Fonctionnalités

- **Champs géographiques** : PointField, PolygonField, MultiPolygonField, etc.
- **Lookups spatiaux** : contains, intersects, distance_lte, etc.
- **Fonctions GIS** : Area, Distance, Length, etc.
- **Backends** : PostGIS, SpatiaLite, Oracle Spatial, MySQL
- **API GeoJSON** intégrée pour les routes API

---

## 32. Tâches Asynchrones

### 32.1 Django Tasks Framework

MangoFlow intègre le Tasks Framework via le package `django-tasks` (compatible Django 5.2+, futur natif Django) pour les tâches en arrière-plan :

```python
from mangoflow import task

@task
def send_welcome_email(user_id: int):
    user = User.objects.get(id=user_id)
    email.send(template='emails/welcome', to=user.email, context={'user': user})

@task(schedule='every 1 hour')
def cleanup_expired_sessions():
    Session.objects.filter(expire_date__lt=timezone.now()).delete()

# Appel
send_welcome_email.enqueue(user_id=user.id)
```

### 32.2 Tâches périodiques

Les tâches planifiées sont configurées via le décorateur `@task(schedule=...)` :

- `schedule='every 5 minutes'`
- `schedule='every 1 hour'`
- `schedule='daily at 03:00'`
- `schedule='cron(0 */6 * * *)'`

---

## 33. Performance et Optimisation

### 33.1 Objectifs de performance

| Métrique | Objectif | Stratégie |
|---|---|---|
| TTFB (première visite) | < 200ms | Django optimisé + cache |
| Navigation SPA | < 100ms | Prefetch + fragment HTML léger |
| Taille runtime JS | < 22 KB gzip (complet), < 5 KB (minimal) | Tree-shaking par page (voir Section 11.1) |
| LCP | < 2.5s | Pas de JS blocking, images optimisées |
| CLS | 0 | Layouts stables, skeleton loaders |
| FID | < 100ms | Runtime non-bloquant |

#### 33.1.1 Protocole de benchmark

Les objectifs de performance sont mesurés selon un protocole standardisé et reproductible :

**Application de référence** : le template `blog` (Section 48.6.2) avec 1000 articles, 50 catégories, 10 000 commentaires, 100 utilisateurs.

**Environnement de mesure** :

| Paramètre | Valeur |
|---|---|
| Serveur | 2 vCPU, 4 GB RAM (ex : DigitalOcean Droplet, AWS t3.medium) |
| Base de données | PostgreSQL 16 sur la même machine |
| Cache | Redis 7 sur la même machine |
| Serveur ASGI | Uvicorn, 4 workers |
| Réseau | Latence simulée 20ms (tc netem) pour reproduire un déploiement cloud |
| Navigateur | Chrome headless, profil "Fast 3G" pour les métriques Web Vitals |

**Outils de mesure** :

| Métrique | Outil |
|---|---|
| TTFB, throughput | `wrk` ou `k6` (1000 requêtes, 10 connexions concurrentes) |
| Navigation SPA | Performance API navigateur (`performance.measure()`) |
| LCP, CLS, FID | Lighthouse CI (3 runs, médiane) |
| Taille runtime JS | `mango build --analyze` (taille gzip mesurée) |
| Queries SQL / requête | Monitoring intégré (Section 23.4) |

**Commande** : `mango benchmark` exécute le protocole complet et génère un rapport :

```bash
mango benchmark --app=blog --report=html
# Génère benchmark_report.html avec les résultats, graphiques et comparaison aux objectifs
```

Les résultats du benchmark sont publiés avec chaque release de MangoFlow pour garantir la non-régression.

### 33.2 Optimisations automatiques

- **Code splitting par route** : chaque page ne charge que le JS/CSS nécessaire
- **Prefetching intelligent** : les routes visibles sont préchargées en arrière-plan
- **Cache multi-niveaux** : navigateur, application (Redis), base de données
- **select_related / prefetch_related automatiques** : le compilateur de templates déduit les relations nécessaires
- **Lazy loading des images** : `loading="lazy"` automatique sur les `<img>`
- **Compression automatique** : Brotli/GZip pour les réponses HTML et les assets
- **Morphing DOM** : au lieu de remplacer le DOM, le runtime effectue un diff minimal
- **Connection pooling** : pool de connexions base de données via django-db-connection-pool

### 33.3 Outils de diagnostic

- `mango dev` affiche le nombre de queries SQL par requête
- Panneau DevTools avec timeline des requêtes, taille des fragments, temps de rendu
- `mango build --analyze` affiche un treemap du bundle pour identifier les modules lourds
- Intégration optionnelle avec django-debug-toolbar (configuré automatiquement en dev)

---

## 34. Déploiement

### 34.1 Build de production

```bash
mango build
# 1. Compile les assets via Vite (minification, code splitting, hashing)
# 2. Collecte les fichiers statiques (collectstatic)
# 3. Compile les templates (vérification des composants, routes, actions)
# 4. Génère le manifest des assets
# 5. Produit un dossier dist/ prêt pour le déploiement
```

### 34.2 Serveurs supportés

| Serveur | Protocol | Usage |
|---|---|---|
| Gunicorn | WSGI | Production classique |
| Uvicorn | ASGI | Production avec WebSocket/async |
| Daphne | ASGI | Alternative Uvicorn |
| Hypercorn | ASGI | HTTP/2 natif |

### 34.3 Cibles de déploiement

La commande `mango deploy` génère les fichiers de configuration pour la cible choisie :

- **Docker** : Dockerfile + docker-compose.yml optimisés multi-stage
- **Fly.io** : fly.toml généré automatiquement
- **Railway** : railway.json + Procfile
- **Render** : render.yaml
- **Heroku** : Procfile + runtime.txt
- **VPS** : systemd units + nginx config + Gunicorn/Uvicorn

### 34.4 Checklist de déploiement

La commande `mango check --deploy` vérifie :

- DEBUG = False
- SECRET_KEY non par défaut
- ALLOWED_HOSTS configuré
- HTTPS activé
- Fichiers statiques collectés
- Base de données de production configurée
- Migrations appliquées
- Logging de production actif
- CSP configuré
- Cache de production configuré

### 34.5 Fichiers statiques en production

Trois stratégies :

- **WhiteNoise** : sert les fichiers statiques directement depuis Django (simple, performant pour les petits projets)
- **Nginx** : proxy inverse sert les fichiers statiques (recommandé en production)
- **CDN** : assets uploadés sur un CDN (Cloudflare, AWS CloudFront, etc.)

### 34.6 Routes de healthcheck

MangoFlow génère automatiquement des routes de healthcheck pour les déploiements containerisés (Kubernetes, Docker Swarm, load balancers) :

| Route | Usage | Vérification |
|---|---|---|
| `/health` | Health check basique | Le processus Django répond (200 OK) |
| `/health/ready` | Readiness probe (Kubernetes) | Django + base de données + cache accessibles |
| `/health/live` | Liveness probe (Kubernetes) | Le processus n'est pas deadlocked |

```python
# app.config.py — personnalisation des healthchecks
config = Config(
    health=Config.Health(
        enabled=True,  # Défaut: True
        path='/health',
        checks=['database', 'cache', 'storage'],  # Checks à inclure dans /health/ready
        auth_token='secret-health-token',  # Optionnel: protéger les endpoints de santé
    ),
)
```

**Checks personnalisés** :

```python
# health/checks.py
from mangoflow import health_check

@health_check('stripe')
def check_stripe():
    """Vérifie la connectivité avec l'API Stripe."""
    try:
        stripe.Account.retrieve()
        return True
    except Exception as e:
        return False, str(e)
```

**Réponse `/health/ready`** :

```json
{
  "status": "healthy",
  "checks": {
    "database": { "status": "up", "latency_ms": 2 },
    "cache": { "status": "up", "latency_ms": 1 },
    "storage": { "status": "up" },
    "stripe": { "status": "up" }
  },
  "version": "1.0.0",
  "uptime": 86400
}
```

### 34.7 Gestion multi-environnements

MangoFlow charge les variables d'environnement depuis plusieurs fichiers `.env` avec un ordre de priorité :

| Fichier | Priorité | Description |
|---|---|---|
| `.env` | 1 (base) | Variables communes à tous les environnements |
| `.env.development` | 2 | Variables spécifiques au développement |
| `.env.production` | 2 | Variables spécifiques à la production |
| `.env.staging` | 2 | Variables spécifiques au staging |
| `.env.local` | 3 (plus haute) | Override local (gitignored, propre au développeur) |

L'environnement actif est déterminé par la variable `MANGO_ENV` (défaut : `development` si `debug=True`, `production` sinon) :

```bash
# Lancer en mode staging
MANGO_ENV=staging mango dev

# Ou dans .env
MANGO_ENV=production
```

**Fichiers `.gitignore`** : au scaffolding, MangoFlow ajoute automatiquement `.env.local` et `.env.*.local` au `.gitignore`. Les fichiers `.env`, `.env.development`, `.env.production` peuvent être versionnés (sans secrets) car les secrets sont surchargés par `.env.local` ou des variables d'environnement système.

### 34.8 Backup et restauration de base de données

```bash
# Backup
mango db backup                          # Backup complet → backups/YYYY-MM-DD_HHMMSS.sql
mango db backup --format=json            # Export en JSON (fixtures Django)
mango db backup --output=my_backup.sql   # Chemin personnalisé
mango db backup --tables=blog_post,blog_comment  # Tables spécifiques

# Restauration
mango db restore backups/2026-04-05_120000.sql
mango db restore --format=json backups/data.json
mango db restore --confirm                # Skip la confirmation interactive
```

**Backups automatiques** : configurable pour exécuter un backup avant chaque migration :

```python
config = Config(
    database=Config.Database(
        backup_before_migrate=True,  # Backup auto avant chaque `mango db migrate`
        backup_dir='backups/',
        backup_retention=10,  # Garder les 10 derniers backups
    ),
)
```

### 34.9 Scaling horizontal WebSocket

Pour les déploiements multi-instances, les WebSockets nécessitent une couche de synchronisation entre les processus :

**Architecture** :

```
┌──────────┐   ┌──────────┐   ┌──────────┐
│ Instance 1│   │ Instance 2│   │ Instance 3│
│ (Uvicorn) │   │ (Uvicorn) │   │ (Uvicorn) │
└────┬─────┘   └────┬─────┘   └────┬─────┘
     │              │              │
     └──────────┬───┴──────────────┘
                │
         ┌──────┴──────┐
         │ Redis Pub/Sub│  ← Channel Layer partagé
         └─────────────┘
```

**Configuration** :

```python
config = Config(
    realtime=Config.Realtime(
        enabled=True,
        engine='redis',
        url='redis://redis:6379/1',
        # Scaling horizontal
        channel_layer='channels_redis.core.RedisChannelLayer',
        capacity=1500,           # Messages max dans le buffer par channel
        expiry=60,               # TTL des messages non consommés
    ),
)
```

**Load balancing** : les WebSockets nécessitent des **sticky sessions** (affinité de session) au niveau du load balancer pour que les reconnexions arrivent sur la même instance. Configuration Nginx recommandée :

```nginx
upstream websocket {
    ip_hash;  # Sticky sessions par IP
    server instance1:8000;
    server instance2:8000;
    server instance3:8000;
}
```

### 34.10 Workers asynchrones (Tasks)

La gestion des workers pour le Django Tasks Framework (Section 32) :

```bash
# Lancer les workers
mango workers                    # Lance 1 worker par défaut
mango workers --count=4          # 4 workers parallèles
mango workers --queue=emails     # Worker dédié à une queue spécifique
mango workers --daemon           # Mode daemon (production)

# Monitoring
mango workers status             # État des workers actifs
mango tasks list                 # Liste des tâches en attente/en cours
mango tasks list --failed        # Tâches échouées
mango tasks retry <task_id>      # Relancer une tâche échouée
mango tasks purge --older=7d     # Purger les tâches terminées de plus de 7 jours
```

**Dashboard des tâches** : accessible dans l'admin Django à `/admin/tasks/`, affichant :
- Tâches en attente, en cours, terminées, échouées
- Temps d'exécution moyen par type de tâche
- Graphique d'activité
- Retry et annulation depuis l'interface

**Configuration** :

```python
config = Config(
    tasks=Config.Tasks(
        backend='database',           # database (défaut) | redis
        default_queue='default',
        queues={
            'default': {'workers': 2},
            'emails': {'workers': 1, 'rate_limit': '100/m'},
            'heavy': {'workers': 1, 'timeout': 600},
        },
        max_retries=3,
        retry_backoff=60,             # Secondes entre les retries (exponentiel)
        failed_task_retention='30d',  # Rétention des tâches échouées
    ),
)
```

### 34.11 Connection pooling

Le connection pooling est intégré dans la configuration de la base de données :

```python
config = Config(
    database=Config.Database(
        engine='postgresql',
        name='myapp_db',
        host='localhost',
        # Connection pooling
        pool=Config.Database.Pool(
            enabled=True,        # Défaut: True en production, False en dev
            min_size=5,          # Connexions minimum maintenues
            max_size=20,         # Connexions maximum
            max_overflow=10,     # Connexions supplémentaires temporaires
            timeout=30,          # Timeout d'acquisition d'une connexion (secondes)
            recycle=3600,        # Recycler les connexions après 1 heure
        ),
    ),
)
```

Le pooling utilise les **persistent connections Django 5.2+** avec le backend `django.db.backends.postgresql` par défaut. Pour les déploiements nécessitant un pooler externe (PgBouncer, Pgpool), le pooling intégré peut être désactivé :

```python
pool=Config.Database.Pool(enabled=False),  # Utilise PgBouncer externe
```

### 34.12 Stabilité mémoire et zero-downtime deployments

Next.js souffre de fuites mémoire documentées en production (GitHub issue #88603) et de problèmes lors des déploiements roulants (Server Actions cassées entre builds). MangoFlow est conçu pour éviter ces problèmes.

#### 34.12.1 Stabilité mémoire

**Architecture stateless par requête** : chaque requête Django est traitée dans un cycle requête/réponse isolé. Les objets créés pendant le traitement sont garbage-collectés à la fin de la requête. Pas d'accumulation d'état en mémoire entre les requêtes (contrairement aux Server Components React qui maintiennent un arbre de composants en mémoire).

**Protections intégrées** :

- **Limite de mémoire par worker** : configurable dans la section déploiement. Quand un worker Gunicorn/Uvicorn dépasse la limite, il est recyclé proprement (les requêtes en cours sont terminées avant le kill) :

```python
config = Config(
    deploy=Config.Deploy(
        worker_max_memory='512MB',    # Recycler le worker au-delà de 512 MB
        worker_max_requests=10000,    # Recycler après 10000 requêtes (prévention fuites lentes)
        worker_max_lifetime=3600,     # Recycler après 1 heure (rotation préventive)
    ),
)
```

- **Pas de cache en mémoire par défaut** : le cache applicatif utilise Redis/Memcached (externe au processus). Les fuites de cache sont donc impossibles.
- **Monitoring mémoire** : la métrique `mango_process_memory_rss_bytes` (Section 23.4) permet de détecter les dérives mémoire en production avant qu'elles ne causent un OOM.

#### 34.12.2 Zero-downtime deployments

**Le problème Next.js** : les Server Actions utilisent des identifiants chiffrés qui changent à chaque build. Pendant un déploiement roulant (rolling update), les requêtes des clients sur l'ancien build arrivent sur les nouveaux serveurs, causant des erreurs "Failed to find Server Action".

**Solution MangoFlow** : les server actions sont identifiées par leur **nom stable** (`blog.create_post`), pas par un hash de build. Un déploiement roulant fonctionne sans interruption :

```
Temps   Serveur A (v1)     Serveur B (v2)     Client
─────   ──────────────     ──────────────     ──────
t0      ✅ Actif           🔄 Démarrage       → Requête vers A (v1)
t1      ✅ Actif           ✅ Prêt            → Requête vers A ou B
t2      🔄 Arrêt           ✅ Actif           → Requête vers B (v2)
t3      ❌ Arrêté          ✅ Actif           → Requête vers B (v2)
```

À aucun moment une requête n'échoue, car :
- Les noms d'actions sont stables entre les builds
- Les assets statiques sont versionnés par hash (l'ancien CSS/JS reste servi tant que des clients l'utilisent)
- Les sessions Django sont stockées en base/cache (pas en mémoire du processus)
- Le signal `SIGTERM` est géré proprement : les requêtes en cours sont terminées avant l'arrêt (graceful shutdown)

**Configuration Docker/Kubernetes recommandée** :

```yaml
# Kubernetes deployment
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0  # Jamais de downtime
  template:
    spec:
      terminationGracePeriodSeconds: 30  # 30s pour terminer les requêtes en cours
      containers:
        - name: mangoflow
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
```

---

## 35. Gestion des Erreurs

### 35.1 Pages d'erreur

Les fichiers `__error.html` dans les dossiers de pages gèrent les erreurs de manière contextuelle :

```html
<!-- pages/__error.html (erreur globale) -->
{% if error.status == 404 %}
    <h1>Page non trouvée</h1>
    <p>La page {{ error.path }} n'existe pas.</p>
{% elif error.status == 403 %}
    <h1>Accès refusé</h1>
{% elif error.status == 500 %}
    <h1>Erreur serveur</h1>
    {% if DEBUG %}<pre>{{ error.traceback }}</pre>{% endif %}
{% endif %}
```

### 35.2 Error overlay en développement

En mode dev, les erreurs Python sont affichées dans un overlay dans le navigateur avec la stack trace complète, le code source, et les variables locales. Les erreurs de template (composant non trouvé, prop manquante, etc.) sont également affichées avec le fichier et la ligne concernés.

### 35.3 Qualité des messages d'erreur

Chaque abstraction MangoFlow produit des messages d'erreur structurés et actionnables. Le format standard inclut :

- **Fichier source et numéro de ligne** (du template ou du fichier Python)
- **L'élément fautif** en surbrillance
- **Le message d'erreur** en langage clair
- **Une suggestion de correction** quand possible

#### Messages d'erreur par abstraction

| Abstraction | Exemple d'erreur | Suggestion |
|---|---|---|
| `{% query %}` | `Model 'blog.Posst' not found in pages/blog/index.html:5` | `Did you mean 'blog.Post'?` |
| `{% query %}` filtre | `Unknown field 'tittle' on model Post in pages/blog/index.html:5` | `Available fields: title, slug, content, ...` |
| `{% component %}` | `Component 'ui/cardd' not found in pages/index.html:12` | `Did you mean 'ui/card'? Found in components/ui/card.html` |
| `{% component %}` prop | `Missing required prop 'title' for component 'ui/card' in pages/index.html:12` | `Add title='...' to the component tag` |
| `x-action` | `Action 'blog.create_postt' not found` (client-side) | `Available actions in blog: create_post, delete_post, toggle_like` |
| `x-store` | `Store 'cartt' not found` (client-side) | `Available stores: cart, auth, ui` |
| `x-data` expression | `ReferenceError: 'opne' is not defined in x-show (pages/index.html:20)` | `Did you mean 'open'? Available in scope: open, count, items` |
| `@action` type hint | `Parameter 'post_id' expects int, got 'abc' in action blog.delete_post` | `Received value: 'abc'. Expected: integer` |
| Route conflit | `Route conflict: pages/about.html and pages/about/index.html both resolve to /about` | `Remove one of them` |
| Guard | `Guard 'require_auth' in pages/dashboard/__guard.py returned invalid response` | `Guards must return None (allow) or redirect()/HttpResponse (deny)` |

**Erreurs à la compilation** (`mango check` et `mango dev`) : les erreurs de template, composants, actions et routes sont détectées au démarrage du serveur et affichées dans le terminal avec les couleurs et le formatage Rich. Le serveur démarre quand même en dev (avec les pages fautives désactivées) pour ne pas bloquer le développement.

**Fuzzy matching** : pour les erreurs de nommage (modèle, composant, action, store, champ), le framework calcule la distance de Levenshtein et propose les noms les plus proches comme suggestions.

### 35.4 Error reporting

En production, les erreurs sont loggées et optionnellement envoyées par email ou vers un service externe (Sentry, etc.) :

```python
config = Config(
    error_reporting=Config.ErrorReporting(
        email_admins=True,
        sentry_dsn='https://...@sentry.io/...',  # Optionnel
    ),
)
```

---

## 36. Système de Plugins

### 36.1 Apps MangoFlow

Le framework supporte les apps tierces via un système de plugins inspiré de `INSTALLED_APPS` Django :

```python
config = Config(
    plugins=[
        'mangoflow-blog',      # Blog clé en main
        'mangoflow-payments',   # Paiements (Stripe, Wave, Orange Money)
        'mangoflow-analytics',  # Analytics intégrés
        'mangoflow-comments',   # Système de commentaires
    ],
)
```

### 36.2 Création de plugins

Un plugin MangoFlow est un package Python qui suit une structure standard et peut fournir des modèles, des composants, des actions, des stores, des routes et des middlewares. Le CLI fournit un générateur :

```bash
mango generate plugin my-plugin
```

### 36.3 Distinction `plugins` vs `INSTALLED_APPS_EXTRA`

Les deux mécanismes permettent d'ajouter des fonctionnalités, mais avec des niveaux d'intégration différents :

| Aspect | `plugins` | `INSTALLED_APPS_EXTRA` |
|---|---|---|
| **Type de package** | Plugin MangoFlow (suit la structure MangoFlow) | App Django classique |
| **Fournit** | Modèles + composants + actions + stores + routes + middlewares | Modèles + vues + templates + admin |
| **Intégration** | Profonde (composants dans `{% component %}`, actions dans `x-action`, stores dans `x-store`) | Standard Django (templates, template tags, vues) |
| **Configuration** | Via `app.config.py` (typée) | Via `django_settings` |
| **Exemples** | `mangoflow-blog`, `mangoflow-payments` | `django-allauth`, `django-debug-toolbar`, `django-rest-framework` |

**Règle simple** : utiliser `plugins` pour les packages conçus pour MangoFlow, `INSTALLED_APPS_EXTRA` pour les packages Django existants.

```python
config = Config(
    # Plugins MangoFlow — intégration native
    plugins=['mangoflow-blog', 'mangoflow-payments'],

    # Apps Django classiques — intégration standard
    django_settings={
        'INSTALLED_APPS_EXTRA': ['django_extensions', 'debug_toolbar'],
    },
)
```

Toutes les apps Django tierces existantes (django-allauth, django-rest-framework, django-celery-beat, etc.) fonctionnent via `INSTALLED_APPS_EXTRA` sans modification.

---

## 37. Outils de Développement

### 37.1 DevTools navigateur

Un panneau DevTools est intégré dans le navigateur en mode développement (retiré en production) :

- **Inspecteur de composants** : arbre des composants, props, slots, état
- **Store inspector** : état de tous les stores, mutations en temps réel
- **Requêtes réseau** : requêtes SPA, actions, WebSocket
- **Performance** : temps de rendu, nombre de queries SQL, taille des fragments
- **Routes** : liste des routes, guards, layouts

### 37.2 Hot Module Replacement

Le HMR fonctionne pour :

- Les templates HTML : mise à jour instantanée sans perte d'état
- Les composants : rechargement isolé du composant modifié
- Le CSS : injection immédiate sans rechargement
- Les actions Python : rechargement automatique du serveur Django
- Les stores : rechargement avec préservation de l'état

#### 37.2.1 HMR des templates et réconciliation d'état

Quand un template HTML est modifié en dev, le serveur Vite notifie le runtime client via WebSocket. Le runtime effectue un **refetch du fragment** (requête SPA vers le serveur qui re-rend le template modifié) puis un **morphing DOM** pour appliquer les changements.

**Réconciliation de l'état réactif `x-data`** lors d'un HMR :

| Type de changement | Comportement |
|---|---|
| **Modification du contenu HTML** (texte, classes, attributs) | Le DOM est morphé, les instances `x-data` avec `id` sont préservées |
| **Modification des valeurs par défaut d'un `x-data`** (ex : `{ open: false }` → `{ open: true }`) | L'état courant est **conservé** — les nouvelles valeurs par défaut s'appliquent uniquement aux nouvelles instances |
| **Ajout d'un nouvel élément `x-data`** | Le nouvel élément est initialisé avec ses valeurs par défaut |
| **Suppression d'un élément `x-data`** | L'instance est détruite, les watchers nettoyés |
| **Ajout d'une nouvelle propriété dans un `x-data` existant** (ex : `{ open: false }` → `{ open: false, count: 0 }`) | L'instance est **recréée** : les propriétés existantes conservent leur valeur courante, la nouvelle propriété est initialisée à sa valeur par défaut |
| **Modification de la structure du scope** (ex : renommage de variable) | L'instance est **recréée** avec les nouvelles valeurs par défaut (pas de mapping intelligent entre anciens et nouveaux noms) |
| **Modification d'un composant** | Seules les instances du composant modifié sont rechargées — le reste de la page est intact |
| **Modification d'un store Python** | Le store JS est regénéré. L'état courant est préservé si les propriétés sont compatibles. Sinon, le store est réinitialisé et un warning est affiché dans la console |

**Fallback rechargement complet** : si le morphing échoue (erreur de rendu, changement de layout), le runtime effectue un rechargement complet de la page (`location.reload()`) avec un message dans la console DevTools.

### 37.3 Debugging

#### 37.3.1 Breakpoints et pdb

Le serveur de développement MangoFlow (`mango dev`) lance Django et Vite dans le **même processus terminal**. Le développeur peut utiliser `pdb`, `ipdb` ou `breakpoint()` dans les actions, vues co-localisées, et tout code Python :

```python
@action
def create_post(request, title: str, content: str):
    breakpoint()  # Le terminal mango dev s'arrête ici
    post = Post.objects.create(author=request.user, title=title, content=content)
    return redirect(f'/blog/{post.slug}')
```

Le débogueur interactif s'ouvre dans le terminal où `mango dev` a été lancé. Le serveur Vite (HMR, CSS) continue de fonctionner dans un thread séparé — seul le thread Django est bloqué par le breakpoint.

#### 37.3.2 Compatibilité IDE

Les débogueurs IDE (VS Code, PyCharm) fonctionnent normalement. Pour VS Code, un fichier `launch.json` est généré au scaffolding :

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "MangoFlow Dev",
      "type": "debugpy",
      "request": "launch",
      "module": "mangoflow.cli",
      "args": ["dev", "--no-browser"],
      "django": true,
      "justMyCode": true
    }
  ]
}
```

#### 37.3.3 Django Debug Toolbar

`django-debug-toolbar` est configuré automatiquement en mode dev (si installé) :
- Le panneau SQL affiche les requêtes exécutées par les `{% query %}` et les actions
- Le panneau Templates affiche les composants rendus et leur contexte
- Le panneau Cache affiche les hits/miss du cache `{% query %}`
- La toolbar est injectée uniquement dans les requêtes full-page (pas dans les fragments SPA)

### 37.4 Génération de types TypeScript

Pour les développeurs qui écrivent du JavaScript custom dans `static/js/`, MangoFlow génère automatiquement des fichiers de définition TypeScript (`.d.ts`) :

```bash
mango generate types  # Génère static/js/mangoflow.d.ts
```

Le fichier généré contient les types pour :

```typescript
// static/js/mangoflow.d.ts (généré automatiquement)

// Actions — paramètres et retours typés
declare namespace MangoFlow.Actions {
  namespace blog {
    function create_post(params: { title: string; content: string; published?: boolean }): Promise<{ redirect: string }>;
    function toggle_like(params: { post_id: number }): Promise<{ liked: boolean; count: number }>;
    function delete_post(params: { post_id: number }): Promise<{ redirect: string }>;
  }
}

// Stores — state, computed et méthodes typés
declare namespace MangoFlow.Stores {
  interface CartStore {
    items: Array<{ product_id: number; price: number; quantity: number }>;
    readonly total: number;    // @computed
    readonly count: number;    // @computed
    add_item(product_id: number, quantity?: number): void;
    remove_item(product_id: number): void;
    clear(): void;
  }
}

// Composants — props typées
declare namespace MangoFlow.Components {
  interface Card {
    title: string;        // required
    subtitle?: string;    // default=''
    variant?: 'default' | 'primary' | 'danger';  // choices
  }
}
```

La commande `mango dev` régénère les types automatiquement quand une action, un store ou un composant est modifié.

### 37.5 VS Code Extension

L'extension VS Code **MangoFlow** est livrée avec le framework (disponible sur le marketplace VS Code) et fournit :

#### 37.5.1 Fonctionnalités intégrées à la v1.0

- **Autocomplétion dans les templates** :
  - Noms de composants dans `{% component '...' %}` (avec preview des props)
  - Noms d'actions dans `x-action="..."` et `{% form '...' %}`
  - Noms de stores dans `x-store="..."` et `$store.`
  - Noms de modèles et champs dans `{% query '...' from='...' filter='...' %}`
  - Props de composants avec leurs types et valeurs par défaut
- **Go-to-definition** :
  - Clic sur un nom de composant → ouvre le fichier `.html` du composant
  - Clic sur un nom d'action → ouvre le fichier `.py` avec le curseur sur le décorateur `@action`
  - Clic sur un nom de store → ouvre le fichier `.py` du store
  - Clic sur un nom de modèle dans `{% query %}` → ouvre le fichier du modèle
- **Diagnostic en temps réel** :
  - Composants, actions, stores et modèles inexistants (souligné en rouge)
  - Props requises manquantes
  - Types incorrects dans les expressions de filtre
- **Snippets** : `mpage`, `mcomponent`, `maction`, `mstore`, `mquery`, `mform`, `mguard`
- **Coloration syntaxique** : les attributs `x-*` et les tags MangoFlow (`{% query %}`, `{% component %}`, etc.) sont colorés distinctement

#### 37.5.2 Architecture (Language Server Protocol)

L'extension utilise un **serveur LSP Python** (`mangoflow-lsp`) qui analyse le projet MangoFlow en arrière-plan. Le serveur est lancé automatiquement par l'extension et maintient un index des composants, actions, stores, modèles et routes du projet.

### 37.6 Mécanisme d'eject partiel

MangoFlow permet de personnaliser le build et la configuration sans éjecter entièrement :

#### 37.6.1 Configuration Vite custom

Un fichier `vite.config.ts` à la racine du projet override la configuration Vite par défaut :

```typescript
// vite.config.ts (optionnel — override la config MangoFlow)
import { defineConfig } from 'vite';
import mangoflow from 'mangoflow/vite-plugin';

export default defineConfig({
  plugins: [
    mangoflow(),  // Plugin MangoFlow obligatoire
    // Vos plugins Vite additionnels ici
  ],
  build: {
    // Override du build MangoFlow
    rollupOptions: {
      external: ['lodash'],
    },
  },
});
```

Si le fichier n'existe pas, MangoFlow utilise sa configuration Vite interne par défaut.

#### 37.6.2 Accès au settings.py généré

Le `settings.py` Django généré par MangoFlow est accessible en lecture pour le debugging :

```bash
mango settings show          # Affiche le settings.py généré
mango settings show --key=DATABASES  # Affiche une clé spécifique
mango settings export > settings.py  # Exporte dans un fichier
```

Pour injecter des paramètres Django arbitraires, utiliser `django_settings` dans `app.config.py` (Section 5.3).

#### 37.6.3 Eject complet (irréversible)

Pour les cas extrêmes, le développeur peut éjecter le projet vers un projet Django classique :

```bash
mango eject  # Génère urls.py, views.py, settings.py — opération irréversible
```

Cette commande convertit le projet MangoFlow en un projet Django standard avec les vues générées, les URL patterns explicites et le `settings.py` complet. Les templates restent compatibles (les tags custom MangoFlow sont conservés via l'installation du package `mangoflow` en mode library).

### 37.7 Diagnostic du runtime client

En mode développement, le runtime client expose des outils de diagnostic :

#### 37.7.1 Console logging

Le runtime émet des logs structurés dans la console navigateur, filtrable par catégorie :

```javascript
// Logs automatiques (activés en dev)
[MangoFlow:Router]   SPA navigate → /blog/hello (prefetched, 45ms)
[MangoFlow:Morph]    DOM morphed: 3 nodes updated, 1 added, 0 removed
[MangoFlow:Action]   blog.toggle_like → 200 OK (optimistic confirmed, 120ms)
[MangoFlow:Store]    cart.items updated: 2 → 3 items
[MangoFlow:WS]       LiveSocket connected (channel: chat/room-1)
[MangoFlow:WS]       live_query 'messages' updated: +1 new record
```

Configurable via la console : `MangoFlow.debug = true` (activer tout) ou `MangoFlow.debug = ['Router', 'Action']` (filtrer).

#### 37.7.2 Source maps

En mode dev, les source maps TypeScript du runtime sont servies. Les erreurs dans la console pointent vers le code TypeScript source du runtime, pas le code compilé. Cela permet aux développeurs avancés de diagnostiquer les problèmes internes.

#### 37.7.3 Panneau DevTools

Le panneau DevTools intégré (voir Section 37.1) inclut un onglet **Diagnostic** avec :
- État de la connexion WebSocket (connecté, reconnexion, derniers messages)
- Liste des live queries actives et leur dernière mise à jour
- Stores actifs avec leur état courant (modifiable en temps réel)
- Historique des navigations SPA avec les temps de réponse
- Historique des appels d'action avec les requêtes/réponses

---

## 38. Support Asynchrone

### 38.1 Vues asynchrones

Django 5.2 supporte les vues async nativement. MangoFlow les intègre de manière transparente :

```python
# actions/external.py
import httpx
from mangoflow import action

@action(async_=True)
async def fetch_weather(request, city: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f'https://api.weather.com/{city}')
        return response.json()
```

### 38.2 ORM asynchrone

Les queries ORM async de Django sont utilisables dans les actions async :

```python
@action(async_=True)
async def list_posts(request):
    posts = [p async for p in Post.objects.filter(published=True)]
    return {'posts': posts}
```

### 38.3 Middleware asynchrone

Les middlewares MangoFlow peuvent être async pour les opérations non bloquantes.

---

## 39. Système de Vérification

### 39.1 Checks intégrés

La commande `mango check` exécute les vérifications Django standard plus des checks MangoFlow :

- Vérification des références de composants (composants utilisés mais non définis)
- Vérification des actions (actions appelées dans les templates mais non définies)
- Vérification des routes (conflits, params non utilisés)
- Vérification des stores (propriétés référencées dans les templates)
- Vérification de la config (valeurs incohérentes ou manquantes)
- Checklist de sécurité (permissions fichiers, secrets, headers)

### 39.2 Checks custom

```python
from mangoflow import check, CheckMessage

@check
def check_stripe_config(app_configs, **kwargs):
    errors = []
    if not settings.STRIPE_KEY:
        errors.append(CheckMessage(
            'STRIPE_KEY is not configured',
            hint='Set MANGO_STRIPE_KEY in .env',
            id='myapp.E001',
        ))
    return errors
```

---

## 40. Accessibilité (a11y)

### 40.1 Principes

MangoFlow s'engage à produire du HTML accessible par défaut, conforme aux directives **WCAG 2.1 niveau AA**. L'accessibilité n'est pas une option — elle est intégrée dans chaque couche du framework.

### 40.2 Composants accessibles

Tous les composants UI fournis par MangoFlow (`button`, `modal`, `dropdown`, `tabs`, `accordion`, `toast`, etc.) incluent par défaut :

- **Rôles ARIA** appropriés (`role="dialog"`, `role="alert"`, `role="tabpanel"`, etc.)
- **Navigation clavier** complète (Tab, Escape, Enter, Espace, flèches directionnelles)
- **Focus management** : le focus est déplacé logiquement (ex : dans la modale à l'ouverture, restauré à la fermeture)
- **Focus trap** : les modales et dropdowns capturent le focus pour empêcher de tabuler en dehors
- **Annonces screen reader** : les changements dynamiques (toasts, mises à jour SPA, erreurs) sont annoncés via `aria-live`

```html
<!-- Le composant modal est automatiquement accessible -->
{% component 'ui/modal' id='confirm' title='Confirmation' %}
    <p>Êtes-vous sûr de vouloir supprimer cet article ?</p>
    {% fill 'actions' %}
        <button @click="$refs.confirm.close()">Annuler</button>
        <button x-action="blog.delete_post" autofocus>Supprimer</button>
    {% endfill %}
{% endcomponent %}
<!-- Génère : role="dialog", aria-modal="true", aria-labelledby, focus trap, Escape pour fermer -->
```

### 40.3 Navigation SPA accessible

- Les navigations SPA sont annoncées aux lecteurs d'écran via une zone `aria-live="polite"` mise à jour avec le titre de la nouvelle page
- Le focus est déplacé vers le contenu principal (`<main>`) après chaque navigation SPA
- Les liens de navigation actifs sont marqués `aria-current="page"`
- Un lien "Skip to content" est injecté automatiquement dans le layout racine

### 40.4 Formulaires accessibles

- Chaque `{% field %}` génère un `<label>` associé via `for`/`id`
- Les erreurs de validation sont liées au champ via `aria-describedby`
- Les champs obligatoires sont marqués `aria-required="true"`
- Les champs invalides sont marqués `aria-invalid="true"`
- Les indicateurs de chargement (`x-loading`) sont annoncés via `aria-busy`

### 40.5 Vérification a11y

La commande `mango check --a11y` effectue une vérification statique de l'accessibilité :
- Images sans `alt`
- Formulaires sans labels
- Contraste insuffisant (si Tailwind est utilisé avec les classes de couleur MangoFlow)
- Heading hierarchy (`h1` → `h2` → `h3` sans saut)
- Composants custom sans rôles ARIA

En mode dev, un panneau d'audit a11y est disponible dans les DevTools navigateur (basé sur axe-core).

---

## 41. Progressive Web App (PWA)

### 41.1 Configuration

Le support PWA est optionnel et activable dans la configuration :

```python
config = Config(
    pwa=Config.PWA(
        enabled=True,
        name='MonApp',
        short_name='MonApp',
        description='Application web moderne',
        theme_color='#FF6B35',
        background_color='#FFFFFF',
        display='standalone',       # standalone | fullscreen | minimal-ui | browser
        orientation='any',
        start_url='/',
        icons=[
            {'src': '/static/icons/192.png', 'sizes': '192x192'},
            {'src': '/static/icons/512.png', 'sizes': '512x512'},
        ],
    ),
)
```

### 41.2 Manifeste et Service Worker

Quand PWA est activé, le framework génère automatiquement :

- **`/manifest.json`** : fichier manifeste Web App à partir de la configuration
- **Service Worker** (`/sw.js`) : avec stratégies de cache configurables

```python
pwa=Config.PWA(
    cache_strategy='network_first',  # network_first | cache_first | stale_while_revalidate
    precache=['/offline', '/static/css/app.css'],  # Pages et assets pré-cachés
    offline_page='/offline',  # Page affichée hors connexion
),
```

### 41.3 Support offline

- **Pages pré-cachées** : les pages listées dans `precache` sont disponibles hors connexion
- **Page offline de fallback** : affichée quand une page non cachée est demandée hors connexion
- **Sync en arrière-plan** : les server actions échouées hors connexion sont mises en queue et rejouées à la reconnexion (via Background Sync API)

### 41.4 Installation

Le tag `{% framework_head %}` injecte automatiquement le lien vers le manifeste et le méta tag `theme-color`. L'invite d'installation du navigateur apparaît automatiquement si les critères PWA sont remplis.

---

## 42. Feature Flags

### 42.1 Système intégré

MangoFlow fournit un système de feature flags pour le déploiement progressif :

```python
# app.config.py
config = Config(
    features=Config.Features(
        backend='database',  # database | config | environment
        flags={
            'new_checkout': False,          # Désactivé par défaut
            'dark_mode': True,              # Activé pour tous
            'beta_dashboard': 'percentage:10',  # Activé pour 10% des utilisateurs
        },
    ),
)
```

### 42.2 Utilisation

**Dans les templates** :

```django
{% feature 'new_checkout' %}
    <button x-action="shop.new_checkout">Nouveau checkout</button>
{% else %}
    <button x-action="shop.classic_checkout">Commander</button>
{% endfeature %}
```

**Dans les actions** :

```python
from mangoflow import feature_enabled

@action
def checkout(request):
    if feature_enabled('new_checkout', request.user):
        return new_checkout_flow(request)
    return classic_checkout_flow(request)
```

**Dans les guards** :

```python
@guard
def require_feature(request, feature='beta_dashboard'):
    if not feature_enabled(feature, request.user):
        return redirect('/404')
```

### 42.3 Stratégies de ciblage

| Stratégie | Syntaxe | Description |
|---|---|---|
| Booléen | `True` / `False` | Activé/désactivé pour tous |
| Pourcentage | `'percentage:10'` | Activé pour 10% des utilisateurs (cohérent par user ID) |
| Utilisateurs | `'users:1,5,42'` | Activé pour les user IDs listés |
| Groupes | `'groups:beta,staff'` | Activé pour les groupes Django listés |
| Règle custom | `'rule:is_premium'` | Fonction Python custom |

Les flags `backend='database'` sont modifiables depuis l'admin Django sans redéploiement.

---

## 43. Concurrence et édition collaborative

### 43.1 Versioning optimiste

Pour prévenir les conflits d'édition simultanée, MangoFlow fournit un mixin de versioning optimiste :

```python
# models/blog.py
from mangoflow.models import VersionedModel

class Post(VersionedModel):
    title = models.CharField(max_length=200)
    content = models.TextField()
    # VersionedModel ajoute automatiquement un champ `version` (entier auto-incrémenté)
```

**Comportement** : quand une action modifie un `VersionedModel`, le framework vérifie que la version côté client correspond à la version en base. Si un autre utilisateur a modifié l'objet entre-temps, une `ConflictError` est levée :

```python
@action
def update_post(request, post_id: int, title: str, content: str, version: int):
    post = Post.objects.get(id=post_id)
    if post.version != version:
        return {'conflict': True, 'server_version': post.version, 'server_data': post}
    post.title = title
    post.content = content
    post.save()  # Incrémente automatiquement post.version
    return {'success': True, 'version': post.version}
```

**Côté client** : le runtime inclut automatiquement la version dans les appels d'action via un champ caché ou `x-params`. En cas de conflit, un callback `x-on:conflict` permet au développeur de gérer l'affichage :

```html
<form x-action="blog.update_post"
      x-params='{"version": {{ post.version }}}'
      x-on:conflict="showConflictModal">
```

### 43.2 ETag automatique

Les routes API retournent automatiquement un header `ETag` basé sur le hash du contenu. Les requêtes avec `If-None-Match` reçoivent un `304 Not Modified` si le contenu n'a pas changé, économisant la bande passante.

---

## 44. Gestion des assets typographiques

### 44.1 Stratégie de chargement des fonts

MangoFlow optimise automatiquement le chargement des polices pour minimiser l'impact sur les Core Web Vitals (CLS, LCP) :

```python
config = Config(
    build=Config.Build(
        fonts=Config.Fonts(
            strategy='swap',        # swap | optional | block | auto
            preload=True,           # Ajoute <link rel="preload"> pour les fonts critiques
            self_host=True,         # Télécharge et sert les Google Fonts localement
            display='swap',         # font-display CSS
            fallback_fonts=True,    # Génère des fallback fonts métriquement proches
        ),
    ),
)
```

### 44.2 Self-hosting des Google Fonts

Quand `self_host=True`, la commande `mango build` :
1. Télécharge les fichiers de fonts depuis Google Fonts (ou l'URL configurée)
2. Les place dans `static/fonts/` avec le format optimal (woff2)
3. Génère les `@font-face` CSS correspondantes
4. Ajoute les `<link rel="preload">` dans `{% framework_head %}` pour les fonts utilisées au-dessus de la ligne de flottaison

### 44.3 Fallback fonts

Le framework génère automatiquement des **fallback fonts ajustées** (override metrics) pour les polices custom, réduisant le CLS (Cumulative Layout Shift) lors du chargement :

```css
/* Généré automatiquement */
@font-face {
  font-family: 'Inter-fallback';
  src: local('Arial');
  ascent-override: 90.49%;
  descent-override: 22.56%;
  line-gap-override: 0%;
  size-adjust: 107.06%;
}
```

---

## 45. Analytics et tracking SPA

### 45.1 Tracking compatible SPA

En mode SPA, les navigations ne déclenchent pas de chargement de page complet, ce qui casse le tracking classique. MangoFlow fournit un système d'événements compatible :

```python
config = Config(
    analytics=Config.Analytics(
        provider='gtag',  # gtag | plausible | matomo | custom | none
        tracking_id='G-XXXXXXXXXX',
        spa_tracking=True,  # Envoie un pageview à chaque navigation SPA
        respect_dnt=True,   # Respecte le header Do Not Track
    ),
)
```

### 45.2 Événements SPA automatiques

Le runtime émet automatiquement un événement `pageview` à chaque navigation SPA. Pour les providers supportés (Google Analytics, Plausible, Matomo), l'appel est effectué automatiquement.

### 45.3 Événements custom

```html
<button @click="$track('add_to_cart', { product_id: {{ product.id }}, price: {{ product.price }} })">
    Ajouter au panier
</button>
```

```python
# Côté serveur
from mangoflow import track

@action
def purchase(request, order_id: int):
    track(request, 'purchase', {'order_id': order_id, 'total': order.total})
```

---

## 46. Multi-tenancy

### 46.1 Stratégies supportées

MangoFlow supporte le multi-tenancy via un plugin officiel :

```python
config = Config(
    plugins=['mangoflow-tenants'],
    tenancy=Config.Tenancy(
        strategy='schema',  # schema | shared | database
        tenant_model='accounts.Organization',
        domain_field='domain',  # Champ du modèle tenant pour le domaine
    ),
)
```

| Stratégie | Isolation | Complexité | Cas d'usage |
|---|---|---|---|
| `schema` | Schéma PostgreSQL par tenant | Moyenne | SaaS avec isolation forte |
| `shared` | Colonne `tenant_id` sur chaque modèle | Faible | SaaS avec données partagées |
| `database` | Base de données séparée par tenant | Haute | Régulation stricte, compliance |

### 46.2 Résolution du tenant

Le tenant actif est résolu automatiquement à chaque requête selon :
1. **Sous-domaine** : `acme.myapp.com` → tenant `acme`
2. **Domaine custom** : `app.acme.com` → tenant `acme` (via le champ `domain_field`)
3. **Header** : `X-Tenant-ID: acme` (pour les API)
4. **Session** : basé sur la session de l'utilisateur (après login)

### 46.3 Isolation des données

Avec la stratégie `schema`, chaque tenant a son propre schéma PostgreSQL. Les queries sont automatiquement scopées au tenant courant :

```python
# Dans une action — le tenant est résolu automatiquement
@action
def list_posts(request):
    # Retourne uniquement les posts du tenant courant
    return Post.objects.all()  # Scopé automatiquement via le search_path PostgreSQL
```

---

## 47. Intégration Data Science et Machine Learning

### 47.1 Positionnement

L'écosystème Python (pandas, NumPy, scikit-learn, TensorFlow, PyTorch, Hugging Face) est un **avantage compétitif unique** que Next.js ne peut pas offrir. MangoFlow permet d'intégrer directement des pipelines de data science et de ML dans une application web sans API séparée.

### 47.2 Utilisation dans les actions

Les librairies data science Python sont directement utilisables dans les server actions :

```python
# actions/analytics.py
import pandas as pd
from mangoflow import action, stream

@action(auth_required=True)
def generate_analytics(request, date_from: str, date_to: str):
    """Génère un rapport analytique avec pandas."""
    orders = Order.objects.filter(
        created_at__range=[date_from, date_to]
    ).values('product__category', 'total', 'created_at')

    df = pd.DataFrame(orders)
    summary = {
        'revenue_by_category': df.groupby('product__category')['total'].sum().to_dict(),
        'daily_trend': df.groupby(df['created_at'].dt.date)['total'].sum().to_dict(),
        'total_revenue': float(df['total'].sum()),
        'avg_order_value': float(df['total'].mean()),
    }
    return summary
```

```python
# actions/ml.py
from mangoflow import action, stream
import joblib

# Charger le modèle une fois au démarrage du worker
_model = joblib.load('models/recommendation_model.pkl')

@action(auth_required=True)
def get_recommendations(request, user_id: int, limit: int = 5):
    """Recommandations personnalisées via un modèle ML."""
    user_features = extract_user_features(user_id)
    predictions = _model.predict(user_features)
    product_ids = predictions[:limit].tolist()
    products = Product.objects.filter(id__in=product_ids)
    return {'recommendations': products}
```

### 47.3 Streaming pour les traitements longs (IA générative)

L'intégration avec les LLMs (Hugging Face, OpenAI, Anthropic) tire parti du streaming d'actions (Section 10.9) :

```python
@action(stream=True, auth_required=True)
def ai_chat(request, message: str, conversation_id: str):
    """Chat IA avec streaming de la réponse token par token."""
    import anthropic

    client = anthropic.Anthropic()
    conversation = Conversation.objects.get(id=conversation_id, user=request.user)

    with client.messages.stream(
        model="claude-sonnet-4-20250514",
        messages=conversation.get_messages() + [{"role": "user", "content": message}],
        max_tokens=1024,
    ) as response:
        full_response = ""
        for text in response.text_stream:
            full_response += text
            yield stream.html(f'<span>{text}</span>')

    # Sauvegarder la réponse complète
    conversation.add_message('user', message)
    conversation.add_message('assistant', full_response)
    yield stream.done({'conversation_id': conversation_id})
```

```html
<!-- Template : interface de chat IA -->
<div x-data="{ message: '' }">
    <div x-ref="chat" class="chat-messages">
        {% for msg in conversation.messages %}
            <div class="{{ msg.role }}">{{ msg.content }}</div>
        {% endfor %}
    </div>

    <form x-action="ml.ai_chat"
          x-params='{"conversation_id": "{{ conversation.id }}"}'
          x-on:stream:html="$refs.chat.insertAdjacentHTML('beforeend', $event.detail.html)">
        <input name="message" x-model="message" placeholder="Posez une question..." />
        <button type="submit" x-loading="Réflexion...">Envoyer</button>
    </form>
</div>
```

### 47.4 Tâches ML en arrière-plan

Pour les entraînements de modèles et traitements batch lourds :

```python
@task(queue='ml', timeout=3600)
def retrain_recommendation_model():
    """Ré-entraîne le modèle de recommandation chaque nuit."""
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier

    data = pd.DataFrame(Order.objects.all().values())
    model = RandomForestClassifier(n_estimators=100)
    model.fit(data[features], data[target])
    joblib.dump(model, 'models/recommendation_model.pkl')
    logger.info(f'Model retrained: accuracy={model.score(X_test, y_test):.3f}')
```

### 47.5 Visualisation de données

MangoFlow fournit des filtres de templates pour la visualisation de données :

```django
{# Graphique en ligne via Chart.js (injecté automatiquement) #}
{% chart 'line' data=daily_revenue title='Revenus journaliers' x='date' y='total' %}

{# Tableau de données avec tri et recherche intégrés #}
{% datatable products columns='name,price,stock,category' sortable=True searchable=True %}

{# Export des données affichées #}
{% export_button data=products formats='csv,xlsx,pdf' %}
```

Les composants de visualisation sont tree-shakés : Chart.js n'est chargé que sur les pages qui utilisent `{% chart %}`.

---

## 48. Migration et Adoption

### 48.1 Migration depuis un projet Django existant

#### 48.1.1 Outil `mango migrate-project`

La commande `mango migrate-project` analyse un projet Django existant et génère une structure MangoFlow initiale :

```bash
cd mon-projet-django-existant
mango migrate-project

┌  MangoFlow Migration Assistant
│
◇  Projet Django détecté : mon_projet (Django 5.2)
│
◆  Analyse en cours...
│  ├── 12 modèles trouvés dans 3 apps (blog, shop, accounts)
│  ├── 28 vues trouvées (15 function-based, 13 class-based)
│  ├── 45 URL patterns dans urls.py
│  ├── 8 templates dans templates/
│  └── 3 middlewares custom
│
◆  Que souhaitez-vous migrer ?
│  ● Structure de projet (app.config.py, dossiers MangoFlow)
│  ○ Structure + modèles (copie dans models/)
│  ○ Tout (structure + modèles + conversion des vues simples en pages)
│
◆  Résultat :
│  ├── app.config.py généré (depuis settings.py)
│  ├── extra_urlpatterns configuré (toutes les routes existantes préservées)
│  ├── models/ créé (symlinks ou copies depuis les apps existantes)
│  └── pages/ créé (vide — prêt pour les nouvelles pages MangoFlow)
│
└  Migration terminée ! Les routes existantes fonctionnent via extra_urlpatterns.
   Ajoutez vos nouvelles pages dans pages/ progressivement.
```

#### 48.1.2 Stratégie de migration page par page

La migration recommandée est **incrémentale** — pas de big bang :

| Étape | Action | Risque |
|---|---|---|
| 1. **Installer** | `pip install mangoflow`, créer `app.config.py`, pointer `extra_urlpatterns` vers les `urls.py` existants | Aucun — l'app existante fonctionne identiquement |
| 2. **Première page** | Créer `pages/nouvelle-page.html` en MangoFlow | Aucun — ne touche pas aux pages existantes |
| 3. **Layout** | Créer `pages/__layout.html` avec le même squelette HTML que les templates existants | Faible — les nouvelles pages héritent du layout |
| 4. **Migrer une vue simple** | Convertir une `TemplateView` en `pages/about.html`, supprimer la route de `urls.py` | Faible — une page à la fois |
| 5. **Migrer les formulaires** | Convertir les `FormView`/`CreateView` en `{% form %}` + `@action` | Moyen — tester la validation |
| 6. **Migrer les vues complexes** | Utiliser des vues co-localisées (Section 8.3.6) pour les vues avec logique complexe | Moyen — préserver le comportement |
| 7. **Supprimer les `urls.py`** | Quand toutes les routes sont migrées, supprimer `extra_urlpatterns` | — |

Chaque étape est indépendante et réversible. Le projet peut rester indéfiniment dans un état hybride (MangoFlow + Django classique).

### 48.2 Vendor lock-in et migration sortante

#### 48.2.1 Évaluation du lock-in

MangoFlow introduit des abstractions propriétaires. Voici l'évaluation honnête du couplage :

| Couche | Couplage MangoFlow | Portabilité |
|---|---|---|
| **Modèles** (`models/`) | Aucun — pur Django ORM | 100% portable vers tout projet Django |
| **Templates HTML** (sans `x-*` ni `{% query %}`) | Faible — Django template engine standard | Portable (supprimer les tags MangoFlow) |
| **Tags `{% query %}`, `{% component %}`** | Fort — syntaxe propriétaire | Nécessite réécriture en vues Django + `{% include %}` |
| **Attributs `x-*`** | Fort — runtime propriétaire | Remplaçable par Alpine.js (syntaxe quasi-identique) ou JS vanilla |
| **Server Actions** (`actions/`) | Fort — protocole RPC propriétaire | Nécessite réécriture en vues Django (API DRF ou formulaires) |
| **Stores** (`stores/`) | Fort — code generation propriétaire | Nécessite réécriture en JS vanilla ou état côté client |
| **File-based routing** (`pages/`) | Moyen — convention de structure | Convertible en `urls.py` classique via `mango eject` |
| **`app.config.py`** | Moyen — wrapper autour de `settings.py` | Convertible via `mango settings export` |
| **Guards / Middlewares de route** | Faible — concept Django standard | Convertible en `LoginRequiredMixin` / middleware classique |
| **Admin, Auth, Tests** | Aucun — pur Django | 100% portable |

#### 48.2.2 Commande `mango eject`

La commande `mango eject` (Section 37.6.3) convertit le projet en Django standard :
- Génère `urls.py` avec tous les URL patterns explicites
- Génère les vues Python correspondant aux `{% query %}` et vues co-localisées
- Exporte `settings.py` complet
- Les attributs `x-*` restent dans le HTML (le package `mangoflow` installé en mode library continue de fournir le runtime JS)
- Les `{% component %}` sont convertis en `{% include %}` avec contexte

#### 48.2.3 Atténuation du lock-in

- Les **modèles, l'admin, l'auth et les tests** sont du pur Django — zéro lock-in
- Les **attributs `x-*`** suivent une syntaxe volontairement proche d'Alpine.js — une migration vers Alpine.js nécessiterait des ajustements mineurs (remplacer `$store` par `Alpine.store`, etc.)
- La commande `mango eject` est toujours disponible comme filet de sécurité
- Le développeur peut utiliser des vues Django classiques dans `pages/` (Section 4.4.2) pour limiter le couplage sur les parties critiques

### 48.3 Compatibilité avec l'écosystème Django

#### 48.3.1 Apps Django tierces testées

| Package | Compatible | Notes |
|---|---|---|
| `django-debug-toolbar` | Oui | Configuré automatiquement en dev (Section 37.3.3). Affiché uniquement sur les requêtes full-page |
| `django-silk` | Oui | Profiling des requêtes SPA et full-page. Installable via `INSTALLED_APPS_EXTRA` |
| `django-extensions` | Oui | `shell_plus`, `show_urls`, etc. fonctionnent via `mango manage` |
| `django-allauth` | Oui | Utilisable via `INSTALLED_APPS_EXTRA` + `extra_urlpatterns`. Alternative au système auth MangoFlow |
| `django-rest-framework` | Oui | Coexiste avec les routes API MangoFlow via `extra_urlpatterns` |
| `django-filter` | Oui | Utilisable dans les vues co-localisées et les routes API |
| `django-cors-headers` | Inutile | MangoFlow intègre son propre CORS (Section 14.1.5) |
| `django-storages` | Oui | Backends S3/GCS/Azure configurables via `Config.Media.storage` |
| `django-celery-beat` | Oui | Alternative au Django Tasks Framework si préféré |
| `django-import-export` | Oui | Fonctionne dans l'admin Django standard |

#### 48.3.2 Template tags tiers

Les template tags Django tiers (`{% load %}`) fonctionnent normalement dans les templates MangoFlow. Le compilateur de templates ne modifie pas le comportement des tags non-MangoFlow :

```django
{% load crispy_forms_tags %}
{% load thumbnail %}

{% query 'posts' from='blog.Post' %}
{% for post in posts %}
    <img src="{% thumbnail post.cover 300x200 crop %}" />
{% endfor %}
```

#### 48.3.3 Middlewares tiers

Les middlewares Django tiers sont ajoutés via `django_settings` :

```python
config = Config(
    django_settings={
        'MIDDLEWARE_EXTRA': [
            'corsheaders.middleware.CorsMiddleware',
            'debug_toolbar.middleware.DebugToolbarMiddleware',
        ],
    },
)
```

Les middlewares tiers s'exécutent dans la chaîne Django standard, avant les middlewares MangoFlow (SPAMiddleware, etc.). L'ordre peut être contrôlé via `MIDDLEWARE_BEFORE` et `MIDDLEWARE_AFTER` dans `django_settings`.

### 48.4 Dépendance Node.js

#### 48.4.1 Justification

Node.js est requis (v20+) pour le build system Vite qui fournit :
- HMR instantané des templates, CSS et JavaScript
- Code splitting par route
- Bundling et minification des assets
- Compilation Tailwind CSS

Ce choix est un compromis délibéré : les alternatives pure-Python pour le bundling d'assets n'offrent pas la même qualité d'expérience développeur (pas de HMR sub-seconde, pas de code splitting, écosystème de plugins limité).

#### 48.4.2 Runtimes alternatifs

MangoFlow supporte **Bun** comme alternative drop-in à Node.js :

```python
# app.config.py
config = Config(
    build=Config.Build(
        runtime='bun',  # node (défaut) | bun
    ),
)
```

Bun est détecté automatiquement s'il est installé et que Node.js ne l'est pas.

#### 48.4.3 Mode sans Node.js (limité)

Pour les environnements sans Node.js (CI minimal, conteneurs ultra-légers), un mode dégradé est disponible :

```bash
mango build --no-vite
```

Ce mode :
- Utilise `collectstatic` Django standard (pas de bundling Vite)
- Pas de code splitting, pas de minification avancée, pas de HMR
- Le runtime MangoFlow est servi en fichier JS pré-compilé (distribué avec le package PyPI)
- Tailwind CSS n'est pas disponible (utiliser Vanilla CSS ou Sass pré-compilé)

Ce mode est destiné au déploiement sur des environnements contraints, pas au développement.

### 48.5 Politique de versioning

#### 48.5.1 Versioning sémantique

MangoFlow suit le **Semantic Versioning 2.0** (semver) :

| Version | Signification | Exemple |
|---|---|---|
| **MAJOR** (X.0.0) | Changements incompatibles (breaking changes) | Suppression d'une API, changement de comportement par défaut |
| **MINOR** (0.X.0) | Nouvelles fonctionnalités rétrocompatibles | Nouveau tag template, nouvelle option de config |
| **PATCH** (0.0.X) | Corrections de bugs et sécurité | Fix de bug, patch de sécurité |

#### 48.5.2 Politique de dépréciation

- Toute fonctionnalité à supprimer est **dépréciée** pendant au minimum **une version MINOR** avant suppression
- Les dépréciations émettent un `DeprecationWarning` Python visible dans les logs et dans `mango check`
- Un **guide de migration** est publié pour chaque version MAJOR avec les changements et les remplacements
- La commande `mango upgrade` détecte automatiquement les usages dépréciés et propose des corrections :

```bash
mango upgrade --check    # Liste les changements nécessaires
mango upgrade --apply    # Applique les corrections automatiques (renommages, etc.)
```

#### 48.5.3 Support des versions

| Version | Support | Durée |
|---|---|---|
| Version MAJOR courante | Fonctionnalités + corrections + sécurité | Jusqu'à la prochaine MAJOR |
| Version MAJOR précédente (N-1) | Corrections de sécurité uniquement | 12 mois après la sortie de la MAJOR suivante |
| Versions plus anciennes | Aucun support | — |

### 48.6 Stratégie pédagogique

#### 48.6.1 Documentation par niveau

| Niveau | Contenu | Public |
|---|---|---|
| **Getting Started** (5 min) | `mango create` → `mango dev` → première page → premier composant → premier formulaire | Tout le monde |
| **Tutorial** (1h) | Construire un blog complet : modèles, pages, actions, auth, déploiement | Développeurs Django |
| **Guides thématiques** | Un guide par fonctionnalité majeure (stores, WebSocket, SSG, tests, i18n, etc.) | Développeurs intermédiaires |
| **Référence API** | Documentation exhaustive de chaque tag, décorateur, config, CLI | Tous niveaux (lookup) |
| **Architecture interne** | Compilateur, runtime, protocole RPC, code generation — pour les contributeurs | Avancé |

#### 48.6.2 Projets de référence

Le framework inclut des **templates de démarrage** accessibles via `mango create --template` :

| Template | Description | Fonctionnalités couvertes |
|---|---|---|
| `blank` | Projet vide minimal | Routing, layout, config |
| `blog` | Blog avec auth, CRUD, commentaires | Modèles, actions, formulaires, auth, pagination, SEO |
| `saas` | Application SaaS avec dashboard | Multi-tenancy, abonnements, admin, feature flags |
| `ecommerce` | Boutique en ligne | Panier (store), checkout, paiements, email |
| `realtime-chat` | Application de chat temps réel | WebSocket, live queries, présence, stores serveur |

Chaque template est un projet complet et fonctionnel, commenté et testé, servant à la fois de point de départ et de documentation vivante.

#### 48.6.3 Équipe de développement

**Taille estimée pour la roadmap (Section 48)** :

| Phase | Durée | Équipe minimum | Profils |
|---|---|---|---|
| Phase 1 (Fondations) | 8 semaines | 2-3 développeurs | 1 Python/Django senior, 1 TypeScript/runtime, 1 CLI/DX |
| Phase 2 (Composants/Actions) | 8 semaines | 3-4 développeurs | + 1 compilateur/template engine |
| Phase 3 (State/Realtime) | 8 semaines | 3-4 développeurs | + 1 WebSocket/Channels |
| Phase 4 (Écosystème) | 12 semaines | 4-5 développeurs | + 1 auth/sécurité, + 1 documentation |
| Phase 5 (Maturité) | Continue | 3+ développeurs + communauté | Core team + contributeurs open-source |

**Compétences clés requises** :
- Django internals (template engine, ORM, middleware chain, signals)
- TypeScript et DOM APIs modernes (Proxy, MutationObserver, IntersectionObserver)
- Bundling et build tools (Vite, Rollup)
- WebSocket et Django Channels
- Analyse statique de code (AST Python, parsing de templates)
- Sécurité web (OWASP, CSP, XSS, CSRF)

---

## Spécifications techniques de niveau 2 — Index

Les spécifications techniques détaillées nécessaires à l'implémentation sont intégrées dans le présent cahier des charges. Ce tableau sert d'index pour les localiser rapidement.

### Compilateur de Templates

| Aspect | Section | Contenu |
|---|---|---|
| Pipeline de compilation (4 étapes) | 8.3.1 | Parsing → Validation → Génération de vue → Optimisation des relations |
| Grammaire du langage d'expression | 8.3.2 | Syntaxe formelle des filtres, annotations, ordres |
| Résolution des valeurs dynamiques | 8.3.3 | Littéraux, `url.*`, `request.*`, contexte template, sanitisation |
| Restrictions de sécurité | 8.3.4 | Modèles/champs accessibles, lookups interdits, `query_hidden_fields` |
| Caching et invalidation | 8.3.5 | Cache explicite, invalidation par signals, limites connues |
| Vues co-localisées (fallback) | 8.3.6 | `@page_context`, fusion du contexte, accès Django complet |

### Runtime Client

| Aspect | Section | Contenu |
|---|---|---|
| Architecture modulaire et budget taille | 11.1, 11.2 | 5 configurations (minimal → dev), tree-shaking, ~22 KB max gzip |
| Langage d'expression `x-*` | 8.5.1 | Sous-ensemble JS sécurisé, expressions interdites, magic properties |
| Résolution des variables | 8.5.2 | Scope local → parents → stores → magic, injection données serveur |
| Cycle de vie des composants réactifs | 8.5.3 | init → update → destroy, `x-init`, réinitialisation SPA |
| Gestion des erreurs | 8.5.4 | Error overlay dev, capture silencieuse prod, Sentry |
| Navigation SPA | 11.3 | Interception, fetch fragment, morphing, History API, scroll |
| Prefetching | 11.4 | Strategies viewport / hover / none |
| View Transitions | 11.5 | API native + fallback CSS |
| Progressive Enhancement | 11.6 | Tableau avec/sans JS, recommandations |
| Diagnostic et logs | 37.7 | Console logging, source maps, panneau DevTools |

### Protocole d'Actions (RPC)

| Aspect | Section | Contenu |
|---|---|---|
| Format de requête | 10.6.1 | POST JSON, headers, CSRF, multipart pour fichiers, chunked upload |
| Format de réponse | 10.6.2 | Status codes, `store_updates`, erreurs de validation |
| Optimistic updates | 10.6.3 | `x-optimistic`, cycle immédiat → confirmation → rollback |
| Broadcast realtime | 10.6.4 | Sélection des destinataires, channels, événements client |
| Timeout | 10.7.1 | 30s défaut client, configurable, AbortController |
| Transactions DB | 10.7.2 | `transaction.atomic()` par défaut, `atomic=False` |
| Politique d'auth | 10.8.1 | Publique par défaut + warning, `auth_required_default` |

### Synchronisation des Stores

| Aspect | Section | Contenu |
|---|---|---|
| Code generation Python → JS | 12.4.1 | Classification client/server, sous-ensemble Python, décorateurs `@client`/`@server` |
| Propagation serveur → client | 12.4.2 | 3 canaux : réponse d'action, WebSocket, initialisation HTML |
| Persistance localStorage | 12.4.3 | Format versionné, migration de schéma, `migrate()` |
| Résolution de conflits | 12.4.4 | last_write_wins, merge, server_authoritative |

### Système de Vues Implicites

| Aspect | Section | Contenu |
|---|---|---|
| Génération de vues depuis `{% query %}` | 8.3.1 (étape 3) | Fonction view interne, construction QuerySet, injection contexte |
| Vues co-localisées (`@page_context`) | 8.3.6 | Fichier `.py` à côté du `.html`, fusion contexte, priorité |
| Vues Django pures dans `pages/` | 4.4.2 | Fichier `.py` sans `.html` = vue Django classique |
| Routes Django classiques | 4.4.1 | `extra_urlpatterns` pour les urls.py existants |

### Morphing DOM

| Aspect | Section | Contenu |
|---|---|---|
| Algorithme (idiomorph) | 11.3.1 | Choix de librairie, processus en 5 étapes |
| Cas limites | 11.3.2 | Focus, vidéos, iframes, animations, `data-mango-persist` |
| Préservation état `x-data` | 11.3.3 | Règle du `id` stable, destruction/recréation, recommandations |
| Scroll restoration | 11.3.4 | Nouvelle page → top, ancre → hash, back/forward → cache position |
| HMR et réconciliation | 37.2.1 | Tableau des comportements par type de changement, fallback reload |

---

## 50. Roadmap de Développement

### 50.1 Phase 1 — Fondations (Semaines 1-8)

**Objectif** : Un projet MangoFlow fonctionnel de bout en bout avec navigation SPA.

- CLI : create, dev, build
- File-based routing avec paramètres dynamiques
- Layouts imbriqués et cascading
- Client runtime : SPARouter + morphing DOM
- Compilation de templates : `{% page %}`, `{% framework_head/scripts %}`
- Intégration Vite : HMR, bundling de base
- Configuration `app.config.py`
- Serveur de développement unifié

### 50.2 Phase 2 — Composants et Actions (Semaines 9-16)

**Objectif** : Système de composants complet et server actions.

- Composants : props, slots, styles scopés
- Réactivité client : attributs x-*
- Server actions : définition, appel, validation
- Data fetching déclaratif : `{% query %}`, `{% fetch %}`
- Guards de routes
- Formulaires : `{% form %}`, `{% field %}`, validation client

### 50.3 Phase 3 — State et Realtime (Semaines 17-24)

**Objectif** : State management et temps réel.

- Stores : définition Python, sync client, computed, persist
- WebSocket : channels, live queries, présence
- Prefetching intelligent (viewport/hover)
- View Transitions API
- Cache multi-niveaux

### 50.4 Phase 4 — Écosystème (Semaines 25-36)

**Objectif** : Complétude fonctionnelle et qualité production.

- Auth complète : OAuth, permissions, pages pré-construites
- Admin étendu : thème moderne, dashboard
- Tests : framework, fixtures, E2E Playwright
- i18n : routes localisées, formatage
- SEO : sitemaps, RSS, Open Graph
- DevTools navigateur
- Déploiement : Docker, Fly.io, Railway
- Documentation complète
- Système de plugins
- Templates de démarrage (blog, e-commerce, SaaS)

### 50.5 Phase 5 — Maturité (Semaines 37+)

**Objectif** : Écosystème et communauté.

- VS Code Extension
- Plugins officiels (payments, analytics, comments)
- Performance benchmarks publics
- Programme de contributions communautaires
- Tutoriels vidéo et guides avancés
- Marketplace de composants et templates

---

## 51. Annexes

### 51.1 Glossaire

| Terme | Définition |
|---|---|
| SPA | Single Page Application — application web chargée une seule fois |
| SSR | Server-Side Rendering — rendu côté serveur (approche MangoFlow) |
| Morphing DOM | Mise à jour minimale du DOM par comparaison |
| Prefetch | Chargement anticipé de ressources avant la navigation |
| Server Action | Fonction serveur appelable directement depuis le HTML |
| Guard | Middleware de route vérifiant l'accès |
| Store | Container d'état global synchronisé serveur/client |
| Fragment | Morceau de HTML renvoyé pour une navigation SPA (sans layout) |
| File-based routing | Génération automatique des routes depuis la structure de fichiers |
| HMR | Hot Module Replacement — rechargement partiel sans perte d'état |

### 51.2 Correspondance Django ↔ MangoFlow

| Concept Django | Equivalent MangoFlow | Notes |
|---|---|---|
| settings.py | app.config.py | Configuration typée et unifiée |
| urls.py | pages/ (file-based) | Routing automatique |
| views.py | pages/*.html + actions/ | Templates déclaratifs + actions |
| templates/ | pages/ + components/ | Structure par fonctionnalité |
| forms.py | {% form %} + actions/ | Rendu auto + validation client |
| manage.py | mangoflow CLI | Plus de commandes, UX améliorée |
| models.py | models/ | Identique, multi-fichiers auto |
| admin.py | models/ (décorateurs) | Décorateurs dans les modèles |
| signals.py | signals/ | Auto-découvert |
| middleware.py | middleware/ + __middleware.py | Global + par route |
| static/ | static/ + Vite | Build system intégré |
| tests.py | tests/ | pytest + Playwright |

### 51.3 Compatibilité Django

MangoFlow maintient une compatibilité totale avec l'écosystème Django. Tout code Django valide fonctionne dans un projet MangoFlow. Le framework n'est pas un fork de Django mais une couche par-dessus Django qui organise et enrichit l'expérience développeur. Le développeur peut à tout moment « descendre » au niveau Django brut pour les cas non couverts par les abstractions MangoFlow.

---

*Fin du Cahier des Charges — MangoFlow v1.0*

*Document généré le 5 avril 2026*
