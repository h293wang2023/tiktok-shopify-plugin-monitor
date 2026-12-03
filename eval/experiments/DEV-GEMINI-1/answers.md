# DEV-GEMINI-1 answers (ask-v5.5)

## D06 (why): Why do merchants fail verification?

### Run 1

The reviews do not show why verification fails, but merchants report several recurring issues during the process:

- **Document rejections:** Rejections of official documents, including IRS EIN documents [1946793], passports or driver's licenses [2002837, 2100480], US federal proof of residence [2254315], and registrations lacking an optional German HRA number [2248767].
- **Address mismatches:** Conflicts when tax forms or mailing records list a home address rather than a separate business or physical facility [1998071, 1979618].
- **AI reviews and lack of manual overrides:** AI rejections where support agents are unable to manually verify documents or override the automated decision [2038502, 2051727, 2386098].
- **Technical loops and form glitches:** Upload screens resetting back to the start [2152439, 2165086], camera motion detection errors during document capture [2100480], and a missing birthday field during corporate setup [2153666].

Worth checking whether the verification loops and rejections in [2051727, 2165086] happen in Seller Center or Business Center.

Areas worth investigating:
- Automated AI document parsing and rejection rules.
- Handling of differing mailing, residential, and operating facility addresses.
- Support workflows for manual document verification when automated systems fail.

### Run 2

The reviews do not show the underlying causes of verification failures, but merchants report several specific issues during the verification process:

- **Document and format rejections:** Merchants report that IDs, passports, driver's licenses, proof-of-residence documentation, and EIN files are rejected or fail upload validation [1946793, 2002837, 2100480, 2254315].
- **Address and registration discrepancies:** Verification is blocked when tax form or mailing addresses differ from business locations [1998071, 1979618], or when local registration numbers (such as an HRA number in Germany) are required [2248767].
- **Automated AI checks and loops:** Merchants state that automated AI reviews deny submissions or reset them into repeated loops, with support agents unable to manually review or override the AI decisions [2038502, 2051727, 2152439, 2165086, 2386098].
- **Interface errors:** In one case, a merchant could not complete verification because the birthday field disappeared during corporate setup [2153666].

Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center.

Areas worth investigating:
- Document scanning and format upload criteria
- Handling of address mismatches between tax documents and operating premises
- Fallback processes for human support to review or override automated AI rejections

## D07 (why): Why aren't merchants' products showing on TikTok?

### Run 1

The reviews do not show the cause, but merchants report several issues that prevent products from showing or listing on TikTok:

- **Sync errors and freezes:** Product synchronization gets stuck in an endless loading loop [1994843], triggers sync errors [2276915], fails inconsistently before randomly passing later [2116517], or repeatedly requires remapping products daily [2047003].
- **Probation and listing limits:** New accounts encounter listing limits (such as 20 or 100 products) during trial or probation periods without the ability to select which items sync [2028479, 2051727, 2330462, 2388925].
- **Category approval delays:** Products in restricted categories require extensive documentation or manual approvals that stall indefinitely [2330417, 2338088].
- **Product takedowns and tagging issues:** Approved products are taken down after initial setup [2268092], or updated product feeds fail to enable product tagging [2292667].

Worth checking whether the sync failures in [2116517, 2292667] happen in the Shopify connector app or in TikTok Shop Seller Center.

**Areas worth investigating:**
- Error handling and timeout issues in the product sync pipeline
- Merchant controls for selecting SKUs during account probation limits
- Delays and automated rejections in restricted category reviews

### Run 2

The reviews do not show the cause, but merchants describe several problems that keep products from appearing or being listed:

- **Sync errors and failures:** sync windows get stuck loading endlessly [1994843], return sync errors [2276915], or fail unpredictably before randomly publishing days later [2116517].
- **Listing limits and probation:** probation periods cap new accounts at 20 or 100 items and randomly select which items sync without letting merchants choose [2028479, 2051727, 2330462, 2388925].
- **Takedowns and restrictions:** products are removed after store approval [2268092], flagged as counterfeit [2207000], or blocked by extensive documentation requests for restricted categories [2330417].
- **Tagging and feed issues:** product feeds update, but merchants cannot tag products despite seeing no errors in the app or shop [2292667].

Worth checking whether listing and sync failures in [2116517, 2292667] happen in Shopify's catalog sync or TikTok Shop's review process.

Areas worth investigating:
- Sync error handling and reporting between Shopify and TikTok.
- Automated moderation and policy enforcement flags on product listings.
- Merchant controls for selecting items under new-seller upload limits.

## D21 (why): Why do merchants find the app's setup confusing?

### Run 1

The reviews do not show the underlying cause of the confusion, but merchants report several specific difficulties during setup:

- **Vague guidance and instructions:** Merchants report that directions are vague and lack helpful educational links, leaving them unsure of what steps to take or what information to enter into input fields [2065302, 2202460].
- **Warehouse configuration:** Warehouse mapping and unmapped warehouse warnings are described as confusing, leading sellers to search online for guidance [2077664, 2080454, 2219415].
- **Unclear workflows across platforms:** Merchants report confusing prompts—such as not realizing they needed to navigate back to Shopify to finish registration—and note contradictions between the app's instructions and Seller Center workflows [2198407, 2243676].
- **Product mapping:** Mapping products and SKUs between Shopify and TikTok is cited as complicated and unclear [2088738, 2148886, 2330417, 2405694].

Areas worth investigating:
- In-app guidance and contextual tooltips for setup fields
- Warehouse mapping workflows and warning messaging
- Alignment between the Shopify sales channel instructions and TikTok Seller Center setup guides

### Run 2

The reviews do not show the underlying causes, but merchants describe where they experience confusion during setup.

What merchants report:
- **Vague directions and input fields:** Merchants report that instructions are vague, leaving them unsure if they are doing things correctly or what details to enter into specific input boxes [2065302, 2202460].
- **Warehouse and shipping settings:** Merchants find warehouse mapping, unmapped warehouse warnings, and shipping setup confusing to configure [2077664, 2080454, 2219415].
- **Product mapping:** Merchants describe product mapping as complicated and note uncertainty about whether their products have actually loaded [2088738, 2148886, 2405694].
- **Confusing navigation and conflicting guidance:** A merchant noted confusion when prompted to connect, cancel, or switch user before realizing they needed to complete registration in Shopify [2198407], while another reported contradictory guides and workflows between the app and Seller Center [2243676].

Worth checking whether the setup and warehouse friction in [2077664, 2243676] stems from the Shopify app interface or Seller Center.

Areas worth investigating:
- In-app tooltips and instructions for warehouse and product mapping.
- Consistency of onboarding steps between Shopify and TikTok Seller Center.

## D20 (counts): How many 1-star reviews reported a problem in the last 12 months?

### Run 1

In the last 12 months (November 2025 to October 2026), there were 79 1-star reviews reporting a problem, which represent 56.0% (79 of 141) of reviews reporting a problem and 1.3% (79 of 5995) of all reviews.

Merchants in these reviews report issues including:
- **Verification obstacles:** Document format rejections, repeated verification loops, and automated rejections by AI without human override [1946793, 2165086, 2386098].
- **Suspensions and withheld funds:** Accounts deactivated or banned without clear violation details, along with frozen balances [1954514, 2090236, 2257828].
- **Order and fulfillment issues:** Orders failing to sync to Shopify, unexpected automatic discounts and free shipping, and orders being canceled and refunded by TikTok despite fulfillment [1957738, 1971469, 2207000, 2257828].
- **Customer support:** Long wait times, reliance on AI bots or scripted replies, and tickets being closed without resolution [2000895, 2028479, 2152947].

For monthly counts and breakdowns over time, see the Trends page.

### Run 2

There were 79 1-star reviews reporting a problem in the last 12 months (November 2025 to October 2026).

- **Share:** This represents 56.0% (79 of 141) of reviews reporting a problem, and 1.3% (79 of 5995) of all reviews.
- **Reported issues:** Common complaints include business and identity verification rejections [1946793, 2254315], new-seller product sync limits [2028479], account suspensions and frozen funds [2090236], and store connection errors [2226869].

Monthly counts are available on the Trends page.

## D31 (counts): In the last three months, what share of reviews were about TikTok Shop verification?

### Run 1

In the last three months (August 2026, September 2026, and October 2026), TikTok Shop verification accounted for 11.5% (3 of 26) of reviews reporting a problem, or 0.3% (3 of 955) of all reviews.

Merchants reported:
- Providing all requested documentation through multiple rounds of AI processing, only for the shop to be denied, with customer service unable to review or override the AI decision [2386098].
- Having to upload verification documents for address and tax status [2377290].
- Being asked by TikTok Shop for a large amount of documentation because kids' shirts were marked restricted when porting products over from Shopify [2330417].

The Trends page shows monthly counts.

### Run 2

In the last three months (August 2026, September 2026, and October 2026), Seller verification and approval accounted for 11.5% (3 of 26) of reviews reporting a problem, representing 0.3% (3 of 955) of all reviews.

Merchants in these reviews reported:
- After submitting requested documentation, multiple rounds of AI processing ended up denying a shop, and customer service could not review or override the AI decision [2386098].
- Having to upload verification documents for address and tax status [2377290].
- Being asked for a large amount of documentation because items were flagged as restricted [2330417].

Worth checking whether the document verification mentioned in [2377290] happens in Seller Center or Business Center.

Monthly counts can be viewed on the Trends page.

## D32 (counts): How many negative reviews were there in August 2026?

### Run 1

In August 2026, there were 4 negative reviews (1–2 stars).

- **Share:** 1.0% (4 of 416) of all reviews
- **August 2026 totals:** 416 all reviews and 12 reviews reporting a problem

Monthly counts can be viewed on the Trends page.

### Run 2

In August 2026, there were 4 negative reviews (1–2 stars), representing 1.0% (4 of 416) of all reviews.

Monthly counts can be viewed on the Trends page.

## D33 (counts): How many reviews reported a problem with TikTok Ads in the last 6 months?

### Run 1

In the last 6 months (May 2026 to October 2026), 7 reviews reported a problem with TikTok Ads, representing 9.3% (7 of 75) of reviews reporting a problem and 0.3% (7 of 2624) of all reviews.

- **Ad costs and budget limits:** Merchants objected to a $30 daily ad requirement or buy-in limit [2221126, 2262040], noted difficulty finding actual costs [2196049], and reported poor customer acquisition costs [2230099].
- **Unintended ad charges:** A merchant reported being charged after clicking promote while trying to navigate the app, unaware that ads were being generated [2120097].
- **Pixel connection:** A merchant reported that an app update prevented a previously created Business Center Pixel with historical data from connecting [2281575].
- **Targeting and creative options:** Merchants reported limited music selections when creating campaigns [2196049] and the lack of ad targeting availability for Ukraine [2083229].

The Trends page shows monthly counts.

### Run 2

In the last 6 months (May 2026 to October 2026), 7 reviews reported a problem with TikTok Ads, representing 9.3% (7 of 75) of reviews reporting a problem and 0.3% (7 of 2624) of all reviews.

Merchants reported:
- **Ad budget requirements:** Concerns over a $30 daily ad spend requirement or buy-in limit [2221126, 2262040].
- **Ad costs and creation:** Difficulties finding actual ad costs, limited music selection for campaigns [2196049], or being charged after clicking promote on automatically generated ads [2120097].
- **Ad performance:** Extremely poor customer acquisition cost [2230099].
- **Technical and regional limitations:** Inability to target Ukraine as an ad region [2083229], and an app update bug preventing an existing Business Center pixel from connecting to the app [2281575].

Monthly counts are available on the Trends page.

## D34 (counts): Which problem was reported most often in the last 6 months?

### Run 1

In the last 6 months (May 2026 to October 2026), two issues tied as the most frequently reported problems: Account connection and login, and Product sync and mapping.

- **Account connection and login:** 15 reviews reporting a problem, representing 20.0% (15 of 75) of reviews reporting a problem and 0.6% (15 of 2624) of all reviews. Merchants report being unable to connect Shopify to TikTok [2307406], encountering errors claiming their account is already connected to another store [2226869], being unable to disconnect the app [2264906], and lacking a Google login option [2355792].
- **Product sync and mapping:** 15 reviews reporting a problem, representing 20.0% (15 of 75) of reviews reporting a problem and 0.6% (15 of 2624) of all reviews. Merchants describe product images failing to update after changes in Shopify [2250471], being unable to unmap items mapped incorrectly [2362561], the app syncing the entire inventory with no option to select individual products [2290585], and complicated mapping that required deleting duplicates and relinking products [2389061, 2405694].

Monthly counts are available on the Trends page.

### Run 2

In the last 6 months (May to October 2026), two categories tied for the most reported problem: **Account connection and login** and **Product sync and mapping**.

- **Account connection and login:** 15 reviews reporting a problem (20.0% (15 of 75) of reviews reporting a problem, and 0.6% (15 of 2624) of all reviews). Merchants reported errors stating an account was already connected to another store [2226869], trouble disconnecting the app from Shopify [2264906], the app failing to recognize a created TikTok account [2253236], the lack of a Google login option [2355792], and general connection or login failures [2224204, 2307406].
- **Product sync and mapping:** 15 reviews reporting a problem (20.0% (15 of 75) of reviews reporting a problem, and 0.6% (15 of 2624) of all reviews). Merchants reported product and tracking number sync failures [2273299], product images not syncing after changes in Shopify [2250471], being unable to sync selected items instead of the entire inventory [2290585], confusion with mapping [2148886], having no way to unmap incorrectly mapped items [2362561], and having to redo manual links to clear duplicates [2389061].

Monthly counts can be viewed on the Trends page.

## D17 (compares): How did general app problems change between September and October 2026?

### Run 1

Reviews reporting general app problems fell between September and October 2026.

- **September 2026:** 7 reviews reporting a problem
- **October 2026:** 2 reviews reporting a problem

The trend is falling.

What merchants reported:
- **September 2026:** Merchants reported UI bugs such as drawers appearing behind modals [2349503], a missing Google login option [2355792], difficulty connecting Shopify and changing store names [2352792], having to repeatedly submit identification and tax verification documents [2352792, 2377290], and unhelpful customer support [2348037, 2352980, 2362561].
- **October 2026:** Merchants reported that customer details no longer imported with names and addresses remaining censored [2393695], and noted that product mapping and shipping setup were complicated [2405694].

Monthly counts are on the Trends page.

### Run 2

Reviews reporting general app problems fell from 7 in September 2026 to 2 in October 2026.

- **September 2026 (7 reviews reporting a problem):** Merchants reported interface glitches with drawers appearing behind modals and preventing settings activation [2349503], the lack of a Google login option [2355792], difficulty connecting Shopify and changing store names [2352792], and having to upload address and tax verification documents [2377290]. They also cited unhelpful support that left issues unresolved [2352980, 2362561] and excessive manual work required to enter metadata [2348037].
- **October 2026 (2 reviews reporting a problem):** Merchants reported that customer names and addresses remained censored and were no longer imported [2393695], and that product mapping and shipping setup felt complicated [2405694].

Monthly counts are available on the Trends page.

## D18 (compares): How has the number of reviews reporting problems changed over the last 6 months?

### Run 1

Over the last 6 months (May 2026 to October 2026), the number of reviews reporting a problem was falling overall, after reaching a high of 20 in June 2026.

Monthly counts:
- May 2026: 16 reviews reporting a problem
- June 2026: 20 reviews reporting a problem
- July 2026: 13 reviews reporting a problem
- August 2026: 12 reviews reporting a problem
- September 2026: 7 reviews reporting a problem
- October 2026: 7 reviews reporting a problem

During these months, merchants reported:
- **Verification and setup:** AI rejecting business verification documents [2216256, 2386098], account connection errors [2226869, 2307406], and an app JavaScript error blocking setup [2213053].
- **Sync and mapping:** Product sync errors [2243676, 2276915], repetitive manual metadata entry [2348037], and an inability to unmap incorrectly mapped items [2362561].
- **Orders and fulfillment:** Automatic order cancellations and customer refunds despite fulfillment [2207000, 2257828], unrecognized pallet shipping [2308537], and censored customer address information [2393695].
- **Support:** Slow or unhelpful assistance, reliance on automated bots, and unanswered requests to close accounts [2219697, 2392652].

Monthly counts and trends are shown on the Trends page.

### Run 2

Over the last 6 months (May 2026 to October 2026), the number of reviews reporting a problem was falling, with a peak in June 2026.

Monthly counts:
- May 2026: 16 reviews reporting a problem
- June 2026: 20 reviews reporting a problem
- July 2026: 13 reviews reporting a problem
- August 2026: 12 reviews reporting a problem
- September 2026: 7 reviews reporting a problem
- October 2026: 7 reviews reporting a problem

During these months, merchants reported:
- **Setup and verification:** business documentation rejected by AI or support [2216256, 2254315, 2386098], JavaScript crashes blocking configuration [2213053], and errors claiming accounts were already linked to another store [2226869].
- **Product and catalog sync:** inventory and image sync failures [2243676, 2250471], repetitive manual metadata entry or mapping difficulties [2348037, 2362561, 2389061], and initial listing limits [2330462].
- **Orders and fulfillment:** automatic order cancellations and refunds to buyers [2207000, 2257828], lack of support for pallet deliveries leading to refunds [2308537], and censored customer address details on imported orders [2393695].
- **Ads and tracking:** Pixel connection bugs preventing linking to Business Center [2281575] and unavailable ad targeting regions [2083229].

Monthly counts and ratings are shown on the Trends page.

## D11 (compares): In the last three months, which problems are increasing?

### Run 1

In the last three months (August 2026 to October 2026), no problem categories are increasing, as monthly counts are too small to tell whether any individual category is rising or falling. Overall, reviews reporting a problem were falling, with 12 in August 2026, 7 in September 2026, and 7 in October 2026.

Categories with the most reports across these months include:

- **Product sync and mapping**: 3 in August 2026, 2 in September 2026, and 3 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Merchants cited time-consuming manual SKU linking [2327003], having no way to unmap items mapped incorrectly [2362561], and having to delete duplicates and redo all product linking [2389061].
- **Shop support**: 1 in August 2026, 1 in September 2026, and 2 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Merchants reported only encountering bots [2338088] and support agents who could not review or override AI decisions [2386098].
- **Orders, shipping and fulfilment**: 1 in August 2026, 0 in September 2026, and 2 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Merchants experienced unrecognised pallet deliveries leading to customer refunds [2308537] and orders arriving with no legitimate shipping address [2393983].

Monthly counts can be viewed on the Trends page.

### Run 2

In the last three months (August 2026 to October 2026), no problem categories are increasing; monthly counts across individual categories are too small to tell whether they are rising or falling.

- **Overall reviews reporting a problem:** 12 reviews reporting a problem in August 2026, 7 in September 2026, and 7 in October 2026 (falling).
- **Product sync and mapping:** 3 reviews reporting a problem in August 2026, 2 in September 2026, and 3 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Merchants noted time-consuming manual SKU mapping [2327003], having no way to unmap items mapped incorrectly [2362561], and needing to redo product linking after deleting duplicates [2389061].
- **Shop support:** 1 review reporting a problem in August 2026, 1 in September 2026, and 2 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Merchants reported unhelpful bot support [2338088], generic answers [2392652], and support agents who could not review or override AI rejections [2386098].
- **Orders, shipping and fulfilment:** 1 review reporting a problem in August 2026, 0 in September 2026, and 2 in October 2026 (monthly counts are too small to tell whether it is rising or falling). Issues included unprovided couriers for pallet deliveries [2308537] and orders with no legitimate shipping address [2393983].

Monthly counts can be viewed on the Trends page.

## D10 (compares): In the last three months, which problems appeared that hadn't appeared before?

### Run 1

In August, September, and October 2026, merchants reported several new problems across fulfillment, product mapping, interface behavior, account settings, and email communications:

- **Fulfillment and order details:** TikTok refusing to provide couriers for pallet deliveries and refunding buyers on delivered orders [2308537], orders arriving with no legitimate shipping address [2393983], and imported orders leaving customer names and addresses censored [2393695].
- **Product mapping:** Having no way to unmap an incorrectly mapped item [2362561], having to delete duplicate links and redo mapping [2389061], and having to manually enter product metadata because existing fields cannot be mapped or reused [2348037].
- **Interface and account management:** Interface drawers appearing behind modals and blocking access to settings [2349503], missing a Google login option [2355792], difficulty changing a store name [2352792], and requests to close a seller account remaining unresolved after four months [2392652].
- **Communications:** Receiving daily email spam from TikTok in various foreign languages [2338088, 2348037].

### Run 2

In the last three months (August to October 2026), several new issues appeared that were not reported in earlier months:

- **Orders and shipping:** A lack of courier support for pallet deliveries resulting in customer refunds despite delivery [2308537], customer names and addresses importing as censored [2393695], and orders arriving with no legitimate shipping address, impacting seller shipping metrics [2393983].
- **Product mapping and categories:** Unresolved category approvals and documentation demands for restricted categories like children's apparel [2330417, 2338088], the inability to unmap an item if mapped incorrectly [2362561], and having to delete duplicates and redo all product linking [2389061].
- **Interface and login:** Setting drawers displaying behind modals so options cannot be activated [2349503], and the lack of a Google login option [2355792].
- **Account management and support:** Support agents lacking the ability to review or override automated AI verification rejections [2386098], requests to close a seller account going unfulfilled after four months [2392652], and difficulty changing a store name [2352792].

## D01 (ask): What problems do merchants report with verification?

### Run 1

Merchants report automated document rejections, verification loops, address mismatches, and automated AI denials during verification.

- **Document and ID rejections:** Valid IDs, driver's licenses, passports, federal proof of residence, and EIN documents are rejected or fail upload formats [1946793, 2002837, 2100480, 2254315]. In Germany, a merchant reported being blocked without an HRA number that is not legally required [2248767].
- **Verification loops:** Submitting required documents repeatedly resets the process back to the beginning, trapping merchants in loops lasting months [2152439, 2165086, 2172203], or requiring repeated identity submissions [2352792].
- **Address conflicts:** Merchants report issues with address document recognition or being forced to use home addresses listed on tax documents instead of business addresses [1979618, 1998071, 2000811].
- **AI denials and lack of manual review:** Automated AI systems deny verification despite merchants submitting dozens of requested documents, and support cannot manually verify or override the AI decision [2038502, 2051727, 2386098].
- **Verification codes:** Merchants report missing SMS codes or an excessive number of verification codes during setup [1959100, 1977651, 2005178].

Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center.

### Run 2

Merchants report automated document rejections, verification loops, and an inability for support to manually override automated decisions.

- **Document and ID rejections:** The system rejects identity documents such as passports or driver's licenses [2002837, 2100480], federal residence proofs [2254315], or EIN files across multiple formats [1946793], and demands documents that are not mandatory in specific countries, such as a German HRA number [2248767].
- **Verification loops:** Submitting required files frequently resets the process back to the beginning or traps merchants in repeated verification loops [2152439, 2165086, 2172203].
- **Automated AI rejections without manual override:** Merchants report AI rejecting verification despite submitting dozens of requested documents, while support agents explain they cannot review or override automated AI decisions [2038502, 2051727, 2386098].
- **Interface errors and address mismatches:** Rigid requirements force merchants to use home addresses from tax forms rather than business locations [1998071, 1979618], photo capture prompts claim documents are moving when fixed [2100480], and setup fields such as birthday inputs disappear [2153666].

Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center.

## D02 (ask): What do merchants say about product sync?

### Run 1

Merchants report that product syncing frequently runs into technical errors, lacks item-level controls, behaves unpredictably, and involves cumbersome mapping.

- **Sync failures and errors:** Merchants experience endless loading screens when attempting to sync [1994843], persistent sync error messages [2276915, 2290866], and failures where products do not sync between Shopify and TikTok Seller Center [2243676, 2273299].
- **Unpredictable behavior:** Syncing is described as inconsistent, with products failing for no apparent reason and later randomly passing [2116517], or product image updates made in Shopify failing to reflect on TikTok [2250471].
- **Lack of item selection:** The app automatically pushes the full inventory without allowing sellers to choose specific items [2066730, 2290585], creating major problems under new-seller probation rules that cap syncing to 100 random items [2028479, 2051727].
- **Mapping difficulties:** Product and SKU mapping is described as complicated and repetitive, requiring merchants to map the same products daily [2047003], redo linking after duplicate issues [2389061], or offering no way to unmap an item that was mapped incorrectly [2362561].

### Run 2

Merchants report frequent sync errors, a lack of control over which items sync, and complicated product mapping.

- **Sync errors and freezing:** Merchants report sync windows getting stuck in endless loading loops [1994843], persistent sync error messages [2276915, 2290866], updated product images failing to sync from Shopify [2250471], and unpredictable sync where products fail and then randomly pass later [2116517].
- **Inability to select products:** The app syncs the entire inventory without an option to choose individual items [2066730, 2290585], or selects random products to sync when new-seller limits apply [2028479, 2051727].
- **Mapping issues:** Merchants describe product and SKU mapping as complicated and time-consuming [2088738, 2327003, 2405694], note that it requires manually re-entering metadata already present in Shopify [2348037], report having to remap the same products daily [2047003], and state there is no way to unmap an item if mapped incorrectly [2362561].

## D03 (ask): What problems do merchants have connecting their accounts?

### Run 1

Merchants report errors, credential and login hurdles, unbinding obstacles, and false conflicts when attempting to connect their accounts.

- **Connection errors and loops:** Merchants report receiving "no server connection" errors [2130484], errors stating the current TikTok version is not supported [2147759], and verification loops that reset the connection process back to the start [2165086, 2224204].
- **Prior connection and disconnect conflicts:** The system blocks connection by claiming the TikTok Shop account is linked to another store or platform when it is not [2226869], merchants cannot disconnect the app from Shopify [2264906], and sellers cannot unbind an account previously linked to WooCommerce [2145580].
- **Login and credential issues:** Accounts are reported as "not found" when connecting to Shopify despite being logged in on other devices [2017515], newly created accounts are not recognized [2253236], fingerprint login is unavailable requiring password resets [1953083], and Google login is not supported [2355792].
- **Setup and linking friction:** Merchants encounter difficulties linking seller storefronts to TikTok profiles [1977651], get stuck at "connect, cancel or switch user" prompts [2198407], or must recreate details to link stores [2323082].

Worth checking whether connection errors in [2017515, 2226869] stem from the Shopify app, TikTok for Business, or Seller Center.

### Run 2

Merchants report errors that block linking their accounts, login credential hurdles, and trouble disconnecting previous platforms.

- **Connection and mismatch errors:** Merchants report errors stating the account is not found [2017515], server connection failures [2130484], and an error claiming the TikTok Shop is connected to another store or platform when it is not [2226869].
- **Prior platform conflicts:** One merchant could not unbind TikTok from WooCommerce after WooCommerce support was removed [2145580], while another could not disconnect the app from Shopify [2264906].
- **Unsupported app version:** A merchant could not connect because Shopify reported the TikTok version was not supported [2147759].
- **Login and account recognition:** Merchants report the app not recognizing a created TikTok account [2253236], the lack of a Google login option [2355792], and having to reset passwords because fingerprint login was not supported during connection [1953083].

Worth checking whether the connection errors in [2017515, 2226869] happen in TikTok for Business, the Shopify app, or Seller Center.

## D04 (ask): Which complaints are about the app itself, not TikTok Shop?

### Run 1

Merchants report technical bugs, unsupported app warnings, interface flaws, and account linking issues directly within the Shopify app:

- **Technical errors and loading failures:** A JavaScript error (`TypeError: Cannot set properties of undefined`) preventing setup after an update [2213053], the app failing to load from Shopify [2230688], sync screens stuck in an endless booting loop [1994843], errors on everything after reinstalling [2267716], and getting stuck on the configuration step [2156645].
- **Unsupported app warnings:** Messages stating the TikTok app is unsupported, needs an update, or is no longer supported by Shopify [2041833, 2048994, 2147759], as well as a lack of integration with Shopify Collective [2048994].
- **Interface defects:** Drawers rendering behind modals so settings cannot be activated [2349503], a terms agreement checkbox requiring zooming in to see [2151575], side bars being too small [2183191], and a missing birthday field during corporate setup [2153666].
- **Connection and disconnection issues:** Inability to disconnect the app from Shopify [2264906], false errors stating the account is already connected to another store [2226869], lack of a Google login option [2355792], and an old Business Center Pixel failing to connect after an app update [2281575].

Worth checking whether account connection errors like [2147759, 2226869] fail within the Shopify app connector or TikTok's account systems.

### Run 2

Merchants report several technical and interface complaints directly concerning the Shopify app rather than TikTok Shop features:

- **App errors and stability:** Merchants encounter JavaScript errors such as "TypeError: Cannot set properties of undefined" preventing setup [2213053], the app failing to load from Shopify or TikTok [2230688], errors across the app after reinstalling [2267716], messages stating the app version is unsupported [2041833, 2048994, 2147759], and lack of integration with Shopify Collective [2048994].
- **Interface and setup flaws:** Interface drawers appear behind modals so settings cannot be activated [2349503], the terms checkbox is too small to see without zooming [2151575], side bars are too small [2183191], the birthday input field disappears during corporate setup [2153666], and there is no Google login option [2355792].
- **Connection and disconnection issues:** Merchants report being unable to disconnect the app from Shopify [2264906], errors claiming an account is connected to another platform [2226869], inability to unbind an old WooCommerce store [2145580], server connection failures [2130484], and an app update bug preventing existing Business Center Pixels from connecting [2281575].

Worth checking whether connection errors in [2226869, 2145580] occur within the Shopify app or TikTok's account systems.

## D05 (ask): What problems do advertisers report?

### Run 1

Advertisers report issues with campaign budgets and unexpected charges, ad performance and targeting, and Pixel and catalog setup.

- **Budgets and costs:** High minimum daily budgets or a $30 daily requirement with no option to make changes [2072085, 2221126, 2262040], difficulty finding the actual costs involved [2196049], and unexpected charges after clicking promote while trying to navigate the app [2120097].
- **Ad performance and targeting:** Sales dropping quickly over time despite budget increases [1959919], poor customer acquisition cost [2230099], Ukraine not being supported as an ad targeting region [2083229], and limited music options for a first campaign [2196049].
- **Pixel and catalog issues:** An app update preventing an existing Business Center Pixel from connecting, with support unable to resolve backend issues [2281575], an inaccessible error message regarding event values [1948915], uncertainty over creating duplicate Pixels and how to delete them [2140164], and an inability to delete catalogs by country [2044895].

### Run 2

Advertisers report problems with ad costs and budget settings, campaign performance, Pixel tracking, and campaign or catalog configurations.

- **Budgets and costs:** Merchants report a high minimum daily budget or a $30 daily ad limit that cannot be changed [2072085, 2221126, 2262040], difficulty finding the actual costs involved [2196049], and unexpected ad charges from accidentally clicking promote without understanding the pay scale [2120097].
- **Ad performance:** Merchants cite poor customer acquisition costs [2230099] and sales dropping rapidly over time even after increasing the ad budget [1959919].
- **Pixels and tracking:** Merchants experience an error message regarding event values that cannot be accessed [1948915], uncertainty over creating duplicate Pixels [2140164], and an app update preventing an existing Business Center Pixel with historical data from connecting [2281575].
- **Catalogs and targeting:** Merchants report being unable to delete catalogs by country [2044895], Ukraine not being available as an ad targeting region [2083229], and limited music choices for campaigns [2196049].

## D09 (ask): What problems do merchants report with orders and shipping?

### Run 1

Merchants report problems with order syncing, automatic cancellations and refunds, missing customer details, shipping costs, and configuration limitations.

- **Order and tracking sync failures:** Orders fail to sync from TikTok to Shopify, leading to missed orders [1971469, 2238615], and shipment tracking numbers fail to sync properly [2273299].
- **Automatic cancellations and refunds:** Orders were cancelled and refunded to buyers even though items had already been shipped, delivered, or fulfilled via Shopify with tracking confirmation provided [2207000, 2257828, 2308537].
- **Missing or censored order information:** Imported customer names and addresses remain censored [2393695], orders arrive without legitimate shipping addresses [2393983], and orders supply only shipping addresses without billing addresses [2273299].
- **Shipping costs and forced discounts:** TikTok automatically applied discounts and free shipping to listings without an option to opt out, deducting shipping costs from seller payouts [1957738], and charged fees for using seller-provided shipping [2066730].
- **Configuration and courier limitations:** Warehouse mapping and unmapped warehouse warnings are confusing [2080454, 2219415], shipping zones have map limitations [2226578], and couriers are not provided for pallet deliveries [2308537].

### Run 2

Merchants report issues with order syncing, automatic cancellations and refunds, forced shipping promotions, address details, and setup settings.

- **Order sync failures:** Orders fail to sync from TikTok to Shopify, leading to missed orders [1971469, 2238615].
- **Cancellations and refunds:** TikTok automatically canceled orders and refunded buyers even though products were already fulfilled, shipped, or delivered, including after shipping adjustments or when using unsupported pallet couriers [2207000, 2257828, 2308537].
- **Automatic free shipping:** TikTok applied free shipping to listings without an option to opt in or out, leaving sellers to cover the shipping costs [1957738].
- **Address and tracking issues:** Merchants report tracking numbers failing to sync [2273299], missing billing addresses needed for tax invoices [2273299], censored customer names and addresses [2393695], and orders arriving without legitimate shipping addresses, which harms shipping metrics [2393983].
- **Setup complexity:** Merchants cite confusion around warehouse mapping and shipping settings [2077664, 2080454, 2405694], as well as limitations when configuring shipping zones on the map [2226578].

## D13 (ask): What problems did merchants in the United States report in June 2026?

### Run 1

In June 2026, merchants in the United States reported issues regarding account connection errors, residence verification, order cancellations with account deactivation, and advertising costs and navigation.

* **Account connection:** A merchant encountered an error stating their TikTok Shop was connected to another platform when it was not [2226869], while another reported that setup failed to recognize their created TikTok account, requiring them to make a new one [2253236].
* **Verification:** A merchant was unable to verify their shop because TikTok would not accept US federal documentation as proof of residence [2254315].
* **Order cancellations and account deactivation:** A merchant reported that TikTok canceled and refunded orders fulfilled through Shopify, issued a violation, deactivated their account, and later erased all records of past orders, appeals, and evidence [2257828].
* **Advertising costs and app navigation:** Merchants reported an unnecessary $30 ad buy-in minimum [2262040], poor customer acquisition costs [2230099], and unintentional ad charges after clicking promote while finding the app difficult to navigate [2120097].

### Run 2

In June 2026, merchants in the United States reported issues with connection errors, document verification and approval delays, order cancellations and account deactivation, and ad settings and costs.

- **Connection and setup errors:** Receiving an error that the TikTok Shop account was already connected to another store or platform when it was not, with no solution from support [2226869]; the setup failing to recognize a created TikTok account [2253236]; and trouble caused by an old Shopify account [2144210].
- **Verification and approvals:** Rejection of submitted US federal documentation for proof of residence [2254315], and waiting several days for approvals and information verification [2221057, 2236033].
- **Canceled orders and deactivation:** TikTok canceling orders and refunding buyers even though items were fulfilled via Shopify, issuing a violation, deactivating the account, and later erasing past orders, appeals, and tickets without returning funds [2257828].
- **Advertising and navigation:** Finding the app hard to maneuver and unintentionally incurring charges from generating ads after clicking promote while exploring the app [2120097], an unnecessary $30 ad buy-in limit [2262040], and extremely poor customer acquisition costs [2230099].

## D14 (ask): What did merchants complain about in 1- and 2-star reviews from August to October 2026?

### Run 1

In 1- and 2-star reviews from August to October 2026, merchants complained about customer support, product mapping and syncing, account setup and closure, orders and shipping, payouts, and login limitations.

- **Support and communication:** Merchants reported absent, generic, or bot-only support [2308730, 2338088, 2392652], problems passed back to the merchant without a fix [2352980], agents unable to override AI onboarding rejections [2386098], and receiving numerous daily emails in various languages [2338088, 2348037].
- **Product mapping and catalog:** Merchants cited extensive manual entry for product metadata [2348037], having no way to unmap items mapped incorrectly [2362561], and having to delete duplicates and redo product linking [2389061].
- **Setup, categories, and closure:** Merchants experienced shop denials from automated AI reviews [2386098], lack of progress on restricted category approvals [2338088, 2348037], and account closure requests left unresolved for months [2392652].
- **Orders and shipping:** Merchants reported that TikTok lacked pallet delivery couriers and refunded delivered items [2308537], orders arrived without valid shipping addresses [2393983], and imported customer names and addresses remained censored [2393695].
- **Other issues:** Merchants complained about TikTok Shop's financial discipline [2316315] and the lack of a Google login option [2355792].

### Run 2

In 1- and 2-star reviews from August to October 2026, merchants reported problems with customer support, product listing and mapping, shipping and orders, setup verification, login, and email communications:

- **Customer support and account closure:** Merchants reported generic, bot-driven, or unhelpful support [2308730, 2338088, 2352980, 2362561, 2392652], support being unable to override AI verification decisions [2386098], and requests to close a seller account going unfulfilled for months [2392652].
- **Product listing and mapping:** Sellers cited excessive manual entry for product metadata [2348037], lack of manual review for restricted categories [2338088, 2348037], no option to unmap items that were mapped incorrectly [2362561], and having to delete duplicates and redo linking [2389061].
- **Orders and shipping:** Complaints included lack of courier support for pallet shipments leading to customer refunds on delivered items [2308537], orders arriving without legitimate shipping addresses [2393983], and customer names and addresses remaining censored rather than importing [2393695].
- **Setup and login:** An AI document review rejected a shop setup [2386098], and a merchant noted the lack of a Google login option [2355792].
- **Other issues:** Merchants cited unacceptable financial discipline [2316315] and receiving frequent daily emails in irrelevant languages [2338088, 2348037].

## D15 (ask): What do merchants say about mapping products?

### Run 1

Merchants describe product mapping as complicated, repetitive, and difficult to manage when errors occur.

- **Complexity and confusion:** Merchants find the mapping process confusing, complicated, or hard to understand [2088738, 2148886, 2405694].
- **Repeated mapping:** The app repeatedly prompts the merchant to map the same products on a daily basis [2047003].
- **Cannot unmap:** There is no option to unmap an item if it was mapped incorrectly [2362561].
- **Manual metadata entry:** There is often no easy way to map or reuse existing product data, forcing sellers to enter the same information manually across products [2348037], while manually linking SKUs takes substantial time [2327003].
- **Rework with duplicates:** A merchant reported being told not to worry about duplicates while linking, but later had to delete duplicates and redo all of the linking [2389061].

### Run 2

Merchants report that product mapping is complicated, repetitive, and time-consuming, with difficulties correcting mistaken mappings.

- **Complexity and confusion:** Merchants state that mapping is too complicated [2088738, 2405694] or that they do not understand the mapping process [2148886].
- **Repetitive manual work:** One merchant reports having to map the same products daily [2047003]. Another notes there is often no easy way to map or reuse existing product data, requiring metadata to be entered manually product after product [2348037]. Merchants also report that linking SKUs manually takes a lot of time [2327003] and that having to delete duplicates forced them to redo all completed linking [2389061].
- **Inability to unmap:** A merchant reports that there is no way to unmap an item if it was mapped incorrectly [2362561].

## D16 (ask): What problems came up most often this year?

### Run 1

In 2026 (January to October 2026), Account connection and login came up most often among reviews reporting a problem.

The most frequent problem categories were:
- **Account connection and login**: 21.7% (26 of 120) of reviews reporting a problem and 0.5% (26 of 4800) of all reviews; merchants experienced broken connections, inability to unbind previous stores, or login failures [2098411, 2145580, 2226869].
- **Product sync and mapping** (tied): 19.2% (23 of 120) of reviews reporting a problem and 0.5% (23 of 4800) of all reviews; merchants cited products failing to sync, sync limits, or having to map the same items repeatedly [2028479, 2047003].
- **Seller verification and approval** (tied): 19.2% (23 of 120) of reviews reporting a problem and 0.5% (23 of 4800) of all reviews; merchants reported rejected identification or business address documents and verification loops [2051727, 2107878, 2254315].
- **Shop support**: 17.5% (21 of 120) of reviews reporting a problem and 0.4% (21 of 4800) of all reviews; merchants reported unhelpful responses, chat disconnects, and lack of resolution [2116517, 2135691].

Worth checking whether the connection and verification loops in [2165086] happen in Seller Center or Business Center.

Monthly counts and breakdowns are available on the Trends page.

### Run 2



## D28 (ask): What did merchants in Mexico report?

### Run 1

Merchants in Mexico reported difficulties with installation and permissions, unhelpful support, shipping zone map limitations, time-consuming SKU linking, and product upload restrictions.

- Installing the apps and handling permissions is hard [1980831].
- Support is frustrating and goes in circles, providing no clear resolution when problems arise [2135691].
- Shipping zones have limitations on the map and need improvement [2226578].
- Linking SKUs manually takes a lot of time [2327003].
- The platform does not allow uploading all products [2388925].

### Run 2

Merchants in Mexico reported issues with app installation, customer support, shipping zone map limitations, manual SKU linking, and product upload restrictions.

- Finding it hard to install the apps and handle permissions [1980831].
- Support being unhelpful and frustrating, with problems going in circles and no clear way to get anything resolved [2135691].
- The system having many limitations on the map regarding shipping zones [2226578].
- Linking SKUs manually taking a lot of time [2327003].
- The platform not letting the merchant upload all of their products [2388925].

## D29 (ask): What problems did merchants report about TikTok Ads in November 2025?

### Run 1

In November 2025, merchants reported issues with an event value error message and declining ad campaign performance:

- An error message was displayed regarding the value of an event, but the merchant could not access it [1948915].
- Campaign results and sales dropped quickly over time even after increasing the budget, which led the merchant to turn off the campaign [1959919].

### Run 2

In November 2025, merchants reported issues with an inaccessible event error message and declining ad campaign performance:

- **Event error:** An error message was displayed regarding the value of an event, but the merchant could not access it [1948915].
- **Ad performance drop:** Campaign results and sales fell quickly over time despite increasing the budget, leading the merchant to turn off the campaign because sales were not maintained after strong initial results [1959919].

## D30 (ask): What do merchants say about data or privacy?

### Run 1

Merchants express concern over data privacy and reporting issues with data access and retention:

- **Unwanted product data sync and retention:** A merchant reported that the app sent product data to TikTok Seller Center without permission and would not allow permanent deletion, calling it a breach of copyright and trademark laws [2066730].
- **Concerns over business and personal data collection:** Merchants expressed concern about handing over business and customer data [2235882], felt the company only wanted their money and data [2392652], and suspected data harvesting after being asked to submit videos of their location and products following an account deactivation [2304646].
- **Censored customer details:** A merchant reported that customer information is no longer imported properly, leaving customer names and addresses censored [2393695].

### Run 2

Merchants express concerns about surrendering business and customer data, unauthorized syncing of store content, and missing or censored customer details.

- **Data collection concerns:** Merchants state the app forces them to hand over business and customer data to unknown parties [2235882], claim the company just wants their money and data [2392652], or suspect requests for videos of their location and products are meant to collect information from Americans [2304646].
- **Unauthorized product data sync:** A merchant reports the app copied product data to Seller Center without permission and prevented them from ever permanently deleting anything [2066730].
- **Censored or missing customer details:** A merchant reports that customer information is no longer imported because names and addresses remain censored [2393695], and another notes the app provides only a shipping address without a billing address for orders [2273299].
- **Historical Pixel data:** A merchant notes that a bug prevented connecting an existing Business Center pixel that held nearly a year of accumulated data [2281575].

## D27 (ask): What do merchants report about verification?

### Run 1

Merchants report repeated rejections of identity and business documents, recurring verification loops, automated denials, and technical errors during document submission.

- **Document and ID rejections:** Passports, driver's licenses, EINs, tax records, and federal proof-of-residence documents are rejected [1946793, 2002837, 2100480, 2254315], with issues arising from address mismatches between home and business locations [1998071, 1979618] or requirements for non-mandatory documents such as an HRA number in Germany [2248767].
- **Verification loops:** Submitting verification documents repeatedly sends merchants back to the start of the process [2152439, 2165086, 2172203], or approvals are granted only to be revoked shortly afterward [1979618, 2107878].
- **Automated decisions and support limits:** Merchants report that AI or automated systems reject submissions, while customer support agents cannot perform manual reviews or override automated denials [2038502, 2051727, 2386098].
- **Technical and submission errors:** Uploads fail across all listed image and document formats [1946793], document scanning falsely reports camera movement [2100480], and required fields such as birthday inputs disappear during corporate setup [2153666].

Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center.

### Run 2

Merchants report repeated document rejections, automated loops, and difficulties verifying addresses and IDs.

- **Document and ID rejections:** Merchants report that IDs, driver's licenses, passports, and federal tax or EIN documents were repeatedly rejected or failed to upload across multiple formats [1946793, 2002837, 2100480, 2254315]. In Germany, a merchant noted verification required an HRA company registration number that is not legally required [2248767].
- **Address mismatches:** The system forced merchants to use the address listed on their tax forms or rejected setups where a home mailing address differed from a physical operating address [1979618, 1998071, 2000811].
- **Repetitive loops:** Merchants describe verification going in circles or resetting back to the beginning after uploading requested files [2152439, 2165086, 2172203].
- **Automated AI reviews:** Merchants report automated AI systems denying verification or rejecting shops, while support staff could not manually edit, review, or override the AI decisions [2038502, 2051727, 2386098].

Worth checking whether the verification loops in [2152439, 2165086] happen in Seller Center or Business Center.

### Run 1

Merchants report frequent document rejections, automated loops, and difficulties verifying identity and business details.

- **Document and address rejections:** Merchants report that government IDs, driver's licenses, proof of residence, and EIN documentation are repeatedly rejected or fail recognition [1946793, 2002837, 2100480, 2254315]. Others report issues when business and tax addresses differ [1998071, 1979618] or when local registration numbers (such as an HRA number in Germany) are demanded [2248767].
- **Loops and repeated attempts:** Merchants describe getting stuck in loops where uploading documents resets the process back to the beginning [2152439, 2165086], or having to enter numerous verification codes and resubmit identity details multiple times [1977651, 2005178, 2352792].
- **Automated reviews and support:** Reviews state that automated or AI systems reject documents without explanation, and support cannot manually review or override the decisions [2038502, 2051727, 2386098].
- **Inconsistencies:** Some note that documents rejected for TikTok Shop were accepted for their ad account [2051727], or that approvals were granted only to be removed shortly after [2107878].

Worth checking whether the verification loops in [2152439, 2165086] happen in Seller Center or Business Center.
