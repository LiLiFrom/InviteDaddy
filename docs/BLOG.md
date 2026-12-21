# Блог: как добавить статью

Блог лежит в папке `blog/`:

- `blog/index.html` — список статей (новые сверху);
- `blog/<slug>.html` — одна статья, например `blog/visa-invitation-letter-explained.html`.

Ссылка «Blog» уже есть в верхнем меню, мобильном меню и подвале на всех страницах.

## Самый простой способ

Напишите в проекте Claude: «напиши статью в блог про …» (тему, страну, аудиторию).
Claude сделает страницу статьи, добавит карточку в список, обновит `sitemap.xml` и откроет PR.

## Вручную

1. Скопируйте `blog/visa-invitation-letter-explained.html` в `blog/<новый-slug>.html`.
   Slug — латиницей, через дефис, без пробелов: `schengen-visa-documents-checklist`.
2. В новом файле замените:
   - `<title>`, `meta description`, `canonical`, `og:*`, `twitter:*`;
   - блок `BlogPosting` (headline, description, datePublished, dateModified, mainEntityOfPage);
   - хлебные крошки (последний пункт);
   - всё внутри `<article class="blog-post">`: заголовок `h1`, дату, текст.
   Шапку и подвал не трогайте.
3. В `blog/index.html` скопируйте блок `<article class="card service-card post-card">…</article>`
   и вставьте копию **первой** в списке, поменяв дату, рубрику, заголовок, ссылку и анонс.
4. В `sitemap.xml` добавьте `<url>` для новой статьи и обновите `lastmod` у `/blog/`.

## Что можно использовать в тексте

- `<div class="answer-box">` — короткий ответ в начале статьи (хорошо для поиска);
- `<ol class="steps">` — нумерованные шаги;
- `<div class="table-wrap"><table class="data-table">` — таблица;
- `<details class="faq-item">` — вопрос-ответ;
- `<div class="disclaimer">` — оговорка в конце.

Внешние ссылки — только на официальные источники, с `rel="noopener" target="_blank"`.
Не обещайте одобрение визы: в конце каждой статьи оставляйте блок-оговорку.
