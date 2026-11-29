# The public site's UI: the user's direction of 2026-11-27

The user's three messages of 2026-11-27, unchanged, below the first line. They sit over
`docs/brief/WORK_ORDER.md` (work order 3) wherever the two disagree. What follows them is claude's
reading and the state of the work, each marked as such.

---

> The site vcore.co.nz has been registered for this site. I will set up as directed. Right now nothing we
> have made so far will be uploaded to vcore. we need to build a perfect ui with intention. all we have
> done so far is prove the engine, but its still not perfect

> Document the same design tokens/style as the vstat site we ripped (not our clone), then use impeccable
> skill to audit, review, and critique the UI and UX. I also like the look of how https://ui.shadcn.com/
> looks with graphs

> The shadcn site isnt loading right for you, its a massive repo of design references. You need you need
> to find another way to look at it

---

## Claude's reading (unreviewed; each line can be reversed by the user)

1. The site built so far is the engine's proof. It is not published. The public site at `vcore.co.nz` is a
   new UI, designed before it is built.
2. Work order 3's date (public-ready by 12 December 2026) no longer governs going public: inferred, confirm.
   Lane A's remaining polish of the current screens stops, and lane C's switch waits for the new UI. The
   engine lanes (B, D, E's classification) carry on as queued: "its still not perfect" is read as the engine
   too.
3. The look the user wants is stock shadcn/ui (Geist, neutral greys, soft cards, its chart conventions),
   which is also what the MTA's vstat is built on. shadcn/ui is open source; the MTA's colours, logo and
   wording are not ours to use.
4. "impeccable" is not a skill installed for this session. The audit and critique were done with the
   installed design critique and accessibility review skills, by a reviewer that had not seen the author's
   reasoning.
5. The site's name is read as "vcore": inferred from the address, confirm how it is written.

## The user's answer to the first proposal (2026-11-27, later the same day)

> 1, i need you to think of our initial goal of flexibility and giving people the power to decide. It looks
> good at the moment, but I think we can really make a difference and beat how vstat designed their platform
>
> 2, install impeccable skill again if not available or rerun all applicable skills, going from essentially
> a start to polish.
>
> 3, merge 170, 171, 172, 173, 174, 175.

## The user's acceptance (2026-11-27, a third message)

> Im happy with the initial design. do a pass which optimises views for web and desktop explicitly. It needs
> to look good on both. make sure on dekstop spacing is relevant and no weird gaps are left. [...]
>
> 1, go for now, it looks good enough.
> 2, merge 176.
> 3, install it.
>
> Also tell me how to set up cloudflare to get this site somewhat live

Claude's reading: the design and its structure are accepted for building (D-163); "for now" is read as
leave to change it later. The layout pass was done on the proposal the same day: the gaps the user marked
on a desktop screenshot (the empty end of a card's control row, the dead area beside the first chart, a
half-empty second row in a card's foot) are closed, measured at 1024, 1280 and 1440 px, with no sideways
scroll at 320, 390, 768, 1024, 1280 or 1440 px. Impeccable's hook is on for this project.

## The re-scope, the same day (the user's words)

> It doesnt need to be public polished. It just needs to be functional for me to use and get stakeholder
> feedback from automotive experts. This will be our sink or swim moment and they will call out wrong
> figures, so im trusting that we finished the data engine to match correct industry standards

And, answering three questions (the dashboard re-export with the GVM group; when the session is; the
domain's registrar):

> 1, do it. 2, this weekend. 3, I have set up a custom domain in cloudflare. leave that to me, i will do the
> manual work on cloudflare when ready.

Claude's reading (D-164): the first thing shown to anyone is a working preview for the user and a few
automotive experts, this weekend (28 or 29 November 2026), not the polished public site. What matters in it
is that every figure stands up and that every field can be asked. The accepted design is its look; lane F's
polished rebuild in `src/` waits for the feedback.

Later the same day, while the preview was being checked (the parts that set direction):

> the vcore.co.nz domain has been activated on Cloudflare. If you can use the CLI to build what you need
> to, do it; otherwise, let me know what you want me to do when ready.
>
> I feel like we can find a solution to the gaps in our data vs MIA. I don't want to have to run a
> verification check every month against MIA, so finding the root cause or fix it ideal. [...]
>
> Our goal is to have a 'set and forget' site which adapts to every months data (within reason).
>
> Caveats like GWM and the sub-brands don't feel right to me; correct me if im wrong, but it should be
> every brand, not a group parent brand. Take Geely, for example: they have Geely, Farizon, and Zeekr, not
> just Geely, as the one brand wouldn't be a true representation of the brands registered.
>
> You can challenge MIA if you genuinely find an error in their thinking; otherwise, bigger problems like
> classifications or segments like heavy trucks or suv need investigation. [...]
>
> what manual data retrieval are we relying on? Say we publish as-is, would any manual intervention be
> needed?
>
> motorcycles and heavy vehicles Need to be moved to their own tab like MTA does, as it skews the figures.
> They need to be siloed from the other numbers unless explicitly built onto the same canvas by the user.

Claude's reading (D-164): three standing rules for the product. **Set and forget**: a month's figures come
from NZTA's open data with no hand work, and nobody checks them against the MIA each month. **Every brand
apart**, as NZTA registers it: a manufacturer's brands are never rolled into one (Geely, Zeekr and Farizon
are three), and a parent is a separate field. **Light vehicles are the default**; heavy vehicles and
motorcycles have pages of their own and enter another page only when the visitor builds them in.

## The domain, maps and controls, the same evening (the user's words)

Answering three questions (whether the notes pull request merges; who may open the uploaded preview; which
address the experts are given):

> 1, merge 178.
> 2. Leave it open for now.
> 3. They get the custom domain added to Cloudflare: vcore.co.nz. It will remain unindexed by Google so the
> public doesn't find it, although im not worried if they do find it over the weekend. Keep preview for
> development.
>
> Two things I want you to do after workers' replies settle.
>
> First, make the heat maps or highlight maps with the shapefile of nz locations, and each region stats and
> regitration stats specific to them. this is related to the location and postcode data.
>
> Second, clean up how the site filters work. There are so many toggles. Also the top bar vehicle filter has
> models which go across two or three choices. Use impeccable skills to help with how users look at controls
> and the behaviour expected.
>
> I want to be able to filter results, not just select groupings.
>
> The site looks good, but it gets a bit confusing navigating and altering charts and pages

And a few minutes later:

> Also, When doing the map, allow users to punch in their PMA postcodes to see the activity which is
> happening in thier PMA. This is useful for dealer analysis

Claude's reading (D-166; each line can be reversed by the user):

- **Two copies.** vcore.co.nz shows a copy the experts are given; the first upload stays as the development
  copy. New work goes to the development copy first and reaches the domain when the user says so.
- **Not in search results, and open.** Every response says it is not for indexing; nobody is asked to sign in.
- **Maps.** Regions, districts and postcode areas shaded by a figure, and a page of figures for each area.
  The figures follow the location plan the user answered on 26 November: every count is shown, and the kind
  of owner is never shown beside, or able to be worked out for, where an owner lives.
- **A dealer's market area ("PMA", a primary market area).** A visitor types a list of postcodes and sees the
  figures for those postcodes added together.
- **Controls.** Filtering results is a first act, not an extra: a visitor narrows a page or a card to chosen
  values of any field. Fewer controls show at rest. "Models which go across two or three choices" is read as:
  a model registered partly as a passenger vehicle, partly as light commercial and partly as heavy changes its
  figure with the Vehicles choice, so a model's whole figure and its split must both be plain.

## Sections, the map and small counts (2026-11-30, the user's words)

With a picture of the side menu of the MTA's vstat (New Vehicles: Overview, Passenger cars, Commercial,
Buyer mix, Brand competition; Used Imports: Overview, Passenger cars, Commercial, Age at import; Other
Vehicle Types: Heavy, Motorcycles):

> WE need a better classification between light, heavy and motorcycles
>
> how vstat segments the data as that is the industry way

And then:

> New vehicles, passenger and commercial, used imports, passenger and commecial, then other vehicle types

On the map:

> Just so the agent is aligned, I should be able to look at a area on a map and see what the makeup of the
> sales are in the selected area region, distric, post code or selected postcode

On small counts, answering whether single vehicles of a brand stay shown in one postcode and whether counts
under 10 stay on the card of the use recorded in an area:

> No vehicles under 10 should not be recorded, only hidden visually if the list is long but always
> accessable to see if needed.

Claude's reading (D-176; each line can be reversed by the user). The first division of the site is New
vehicles, Used imports and Other vehicle types; inside the first two, Overview, Passenger and Commercial.
New or used is a section, not a switch, and passenger or commercial is a page, not a filter. This replaces
the form of "light vehicles are the default" above; the lines between the classes stay where they are.
Choosing a place on the map shows that place's makeup beside the map, at every level. A count is never
left out for being small; a long list folds its small rows away and every row stays reachable. `CLAUDE.md`
now carries these ("How the site is divided", the canvas page's list, the non-goal on `POSTCODE`).

## Where it has got to (2026-11-27, end of day)

- **Nothing in `src/` has changed.** The design is accepted (D-163, over D-162); lane F builds it.
- The proposal was remade twice. In its third version every page is a canvas someone started for the
  visitor: one bar recounts the whole page (what is counted, over which period, ending in which month, only
  which powertrain); every card states its answer, then offers a field picker with a line defining each
  field and a row of chart types, and recounts where it stands; cards are added and removed with an undo;
  the page is kept in the browser; the full editor is the same card with the field list beside it. It is a
  working page outside the repository, drawn with the October 2026 build's figures.
- The Impeccable design skill was installed for the maintainer's user (no hook) and run from its first
  step: `PRODUCT.md`, the surface brief with its direction contract (`.impeccable/surfaces/`), its
  detector (6 findings, 4 fixed, 2 read as false by two reviewers), a critique (25 of 40), an audit (13 of
  20; every text colour passes 4.5 to 1), a finish review ("fix", eight material fixes), one fix batch, a
  verdict pass (seven resolved, one partial, three regressions), a second batch and a second verdict pass
  (the three regressions resolved, none new), and `DESIGN.md`.
- Open for the build: a filter on any field and a card's own condition; an address that carries the page's
  choices; a light and heavy vehicle switch (waits for data); change shown in vehicles as well as per cent;
  one colour per value from reference data. Not done: a real phone, Safari, a screen reader.
- vstat's tokens and style, read from its stylesheet as mirrored on 25 November, are written up in the
  private study folder beside the earlier design notes, with stock shadcn's for comparison.

## What the proposal keeps from `CLAUDE.md`

Every invariant, the six shapes and the rule table (a card offers only the chart types the table allows),
sentences from templates, no vehicle row in the browser, no tracking and no third-party requests (the site
serves its own type), existing canvas and Build links, and the first chart inside 3 seconds on the phone
profile. Nothing in it needs a change to a hard rule. Two things it changes, each for the owner to confirm:
the typefaces (Geist in place of the two now shipped) and direction shown by an arrow in ink, not by green
and red.
