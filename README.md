# African Food Recipes Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25584929.svg)](https://doi.org/10.5281/zenodo.25584929)

How African foods look, smell, taste, feel and sound: who noticed, which source says so, and what nobody has recorded yet.

This is every published post on [African Food Recipes](https://www.africanfood.recipes), by Ivy Newton, as data you can open in a spreadsheet or load into code.

## What is in version 1.0.1

| File | One row is | Rows |
|---|---|---|
| `data/posts.csv` | a post: title, link, dates, series, labels and full text | 24 |
| `data/senses.csv` | one sense of one food | 76 |
| `data/sources.csv` | one entry from a post's Sources list | 186 |
| `data/swallow_dishes.csv` | one fufu or swallow dish | 8 |
| `data/posts.json` | a post, with its original HTML | 24 |
| `data/summary.json` | counts, and what changed in the last refresh | |

These counts are for version 1.0.1. `data/summary.json` always has the current ones.

## The gaps are data

Of the 76 sense rows, 15 say "Not recorded yet" and 1 is only partly recorded. That means no source was found that says what the food smells or sounds like. It does not mean the food has no smell or sound. Please don't delete these rows or fill them in with a guess.

`status` in `senses.csv` is one of:

- `recorded`: a source or a named person describes it.
- `partly recorded`: something is described, but the main point is missing.
- `not recorded yet`: no description was found. Any words after that phrase are a note about the gap.

## Columns

**posts.csv**: `post_id`, `food` (the post title), `url`, `published`, `updated`, `author`, `series`, `labels`, `has_recipe`, `sense_rows`, `source_count`, `word_count`, `plain_text`, `content_sha256`

**senses.csv**: `post_id`, `food`, `url`, `sense`, `sense_detail`, `status`, `what_to_notice`, `what_it_tells_you`, `who_noticed`

**sources.csv**: `post_id`, `food`, `url`, `source_number`, `source_text`, `source_urls`, `archived_copy` (the link goes to the Internet Archive), `page_offline` (the source page is gone)

**swallow_dishes.csv**: `dish`, `made_from`, `how_it_feels_and_tastes`, `swallow_or_chew`, `who_noticed`, `url`

`post_id` joins the files. Lists inside a cell are split by `; ` (labels, series) or ` | ` (links).

## Know before you use it

- Only posts with a sense table have rows in `senses.csv`. The other posts are in `posts.csv` with `sense_rows` set to 0.
- A post with no Sources list has `source_count` 0. Its sources may be named in the text instead.
- `sources.csv` also holds a few entries that are not publications, such as "The amounts are this recipe's own."
- "Excerpt read" in a source means only part of that source was read.
- Scheduled posts and drafts are not included.
- Reader tasting notes are not included.
- This is not medical advice, and it makes no health claims.

## Refreshing

The files refresh every Monday from the blog's public feed, and only change when a post has changed. To run it yourself:

```
pip install beautifulsoup4
python scripts/build_dataset.py
```

## Related work by Ivy Newton

- [The African Gourmet Archival Dataset](https://doi.org/10.5281/zenodo.25524276): the posts of The African Gourmet.
- [Foodway Record](https://doi.org/10.5281/zenodo.25547569): a format for recording who speaks for, teaches and works behind African food practices.

## How to cite

> Newton, Ivy. *African Food Recipes Dataset: Sight, Smell, Taste, Touch and Sound in African Foodways*. Version 1.0.1. Zenodo, 2026. https://doi.org/10.5281/zenodo.25584930

To cite the dataset as a whole and not one version, use https://doi.org/10.5281/zenodo.25584929

Use "Cite this repository" on GitHub, or see `CITATION.cff`. ORCID: [0009-0005-1533-5414](https://orcid.org/0009-0005-1533-5414)

## License

[Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Use it, share it and adapt it, as long as you credit Ivy Newton. Photos are not part of this dataset; the links to them in the HTML keep their own terms. Short quotes from other writers belong to those writers.
