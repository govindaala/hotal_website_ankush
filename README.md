# Hotel Tulsi — Garoth

Premium responsive hotel and restaurant website with a Supabase-backed content editor and booking enquiries.

## Local development
1. Install Node.js 20+.
2. Copy `.env.example` to `.env`.
3. Set `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` to your Supabase project URL and publishable/anon key.
4. Run `npm install` and `npm run dev`.

## Supabase setup
1. Create a Supabase project.
2. Run `supabase/schema.sql` in the Supabase SQL Editor.
3. Create an admin user in Authentication → Users.
4. In that user's **app_metadata**, set `{"role":"admin"}`. Never use user_metadata for authorization.
5. Add the two Vite environment variables to the hosting service.

The public website reads the `site_content` JSON record. Enquiries are stored in `booking_requests`. RLS permits public content reads and enquiry inserts; only an admin JWT with app_metadata role=admin can manage content and read/manage enquiries. Never expose a service_role or secret key in browser code.

## Admin
Open `/admin` and sign in using the Supabase admin user. The editor manages hotel details, homepage hero, about section, rooms, restaurant menu, gallery, facilities and reviews. You can edit text, prices, contact information, image URLs and add/remove list items by editing the JSON for each section, then selecting **Publish changes**.

## Preview mode
Without Supabase variables the website renders sample content. Local admin publishing is not enabled until Supabase is configured; booking enquiries require Supabase.

## Before going live
Replace illustrative Unsplash photos with Hotel Tulsi's real photos, and enter the verified phone/WhatsApp number, full address, actual room tariffs and restaurant menu/prices. Current copy and images are demonstration content, not verified business facts.
