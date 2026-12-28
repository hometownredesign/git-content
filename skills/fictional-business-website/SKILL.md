---
name: fictional-business-website
description: Build a polished, responsive one-page website with real photos and inline CSS for a fictional business. Use for any mock or made-up company site.
---

# Fictional business website

Deliver one self-contained .html file. Start building right away; take the business type and location from the request and invent the rest.

## Requirements
- No emojis or symbol icons (including checkmarks) anywhere in the page. Use plain text and ordinary HTML lists.
- Real photographs, never cartoons or illustrations, especially in the hero. A simple drawn service-area map is fine.
- At least 6 images, one of them a full-bleed hero.
- CSS in `style=""` attributes. Keep a small `<style>` block only for media queries, hover and focus states. A short Python build script that turns class names into inline styles keeps this easy to edit.
- Responsive at desktop (1280px) and phone (390px) widths.

## Page structure
Adapt the labels to the business:
1. Navigation with a call-to-action button
2. Full-bleed hero: headline, one sentence, two buttons, dark overlay for legibility
3. Strip of four key facts (timing, fee, warranty, hours)
4. Services: four photo cards
5. Why us: photo beside three promises
6. How it works: three steps
7. Price ranges beside a photo
8. Service area: map plus a short FAQ
9. Booking form (handled in script, sends nothing)
10. Footer with fictional notice and photo credits

## Style starting point
Serif headings, sans-serif body, rounded cards, soft shadows. The first site used navy #12263a, cream #f6f1e7, copper #b9542b and amber #f4b860. Choose a palette and headline that fit each new business and its location.

## Finding photos
- Use WebFetch on `https://unsplash.com/s/photos/<subject>` and ask for free (not Unsplash+) photos with photographer, description and images.unsplash.com URL.
- Never invent a photo URL or ID.
- Size with `?auto=format&fit=crop&q=75&w=...&h=...`; add `srcset` on the hero.
- Write honest alt text, give images a background color, and credit photographers in the footer.
- Avoid photos showing another company's branding.
- If the photos can't be viewed, say they were chosen from descriptions and ask the user to look them over.
- If the user attaches their own photos, embed those instead.

## Keep it clearly fictional
- Invented name, 555-01xx phone number, `.example` email, no real street address.
- Footer states the company, prices and contact details are made up, and that people pictured are not affiliated.
- No invented reviews or testimonials presented as real.
- Never imitate a real business.

## Check and deliver
- Screenshot both widths with Playwright. If photo hosts are blocked, route them to a placeholder image to test layout.
- Check for horizontal overflow, overlapping map labels, text contrast over the hero, and stray emojis.
- Send the .html file. Claude artifacts block remote images, so don't publish a hotlinked version as an artifact; to publish, the photos must be embedded from files.
- Reply briefly: what was built, what is made up, and anything not verified.
