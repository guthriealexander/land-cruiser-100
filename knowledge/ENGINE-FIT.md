# Engine position and driveline fit

**2006 U.S. Land Cruiser UZJ100, left-hand drive, VVT-i 2UZ-FE, A750F and HF2A.** The model assumes a build date in 2005.

[See the side cutaway](https://land-cruiser-100.guthriealexander.workers.dev/?view=engineprofile) · [Look behind the engine](https://land-cruiser-100.guthriealexander.workers.dev/?view=firewall) · [Follow the driveline](https://land-cruiser-100.guthriealexander.workers.dev/?view=powertrain)

## How much room is behind the engine?

The previous model put the powertrain too far forward relative to its supports. The revised engine, transmission and transfer case sit **60 mm farther back**. The silver cover also extends farther back and rises over the intake. Both changes affect the gap seen with the hood open.

A scan of a 2006 U.S. truck shows about **70 mm** from the rear cover edge to the visible lip in plan view. The fitted model gives about **73 mm** at the center. The deeper firewall is a separate panel. Neither scan can confirm its distance from the engine.

| Nearest surfaces in the model | Original | After powertrain alignment | After scan fit |
| --- | ---: | ---: | ---: |
| Cover to dash panel, including the firewall ledge | 335 mm | 203 mm | 183 mm |
| Cover to cowl top panel | 259 mm | 124 mm | 73 mm |
| Cover to hood insulation | 33 mm | 20 mm | 20 mm |

These rounded measurements use vertices against the opposite surface in both directions. They describe the model only. None is a Toyota installation specification or a measure of usable hand space. Heater hoses, wiring, pipes and air valves occupy the space behind the engine. The engine block, plastic cover, cowl and firewall are different landmarks.

## What sets the position?

- The 2006 owner’s manual shows the engine compartment on printed page 308. Two 2006 engine bay photos taken from different viewpoints helped compare the cover, fan shroud and cowl. Perspective and cover shape can change the apparent gap.
- Toyota’s engine bay drawing DI-3, suspension and body datums DI-9 and frame drawings DI-14 to DI-17 constrain the fixed structure. The drawings give distances between landmarks. Their registration to the axle and ground is approximate. The checked pages give no direct crankshaft-to-firewall or cover-to-firewall dimension.
- In Toyota RM0010U, Engine Assembly, compare the components with installation steps 20–21 and 31 and removal steps 37–38. The two [front insulators](https://land-cruiser-100.guthriealexander.workers.dev/?view=mounts) sit on inclined seats. The [bracket detail](https://land-cruiser-100.guthriealexander.workers.dev/?view=mountdetail) shows the post and block attachment.
- The strongest longitudinal check in the model comes from the [rear support](https://land-cruiser-100.guthriealexander.workers.dev/?view=rearmount). Its lower studs are centered about 955 mm behind the front axle. Moving the upper attachment midpoint from 895.5 to 955.5 mm brings the support over the crossmember. This is the reason for the 60 mm correction. The original crossmember and bracket geometry carry uncertainty. See the automatic transmission plate, installation article and transfer assembly.

## What moved with the engine?

The bellhousing and transfer joint move together. The body, frame rails, radiator and differentials retain their locations. The transfer extension housings were reshaped so the front output moved back 25 mm and the rear output 70 mm. Both shaft tubes were rebuilt between their end fittings. The slip connections move separately as the suspension changes height.

| Reference at normal modeled ride height | Flange face centers | Universal-joint centers |
| --- | ---: | ---: |
| [Front propeller shaft](https://land-cruiser-100.guthriealexander.workers.dev/?view=frontshaft) · Toyota components | 640 mm | 549 mm |
| [Rear propeller shaft](https://land-cruiser-100.guthriealexander.workers.dev/?view=rearshaft) · Toyota components | 1,273 mm | 1,182 mm |

The shaft lengths above are model observations for checking endpoint placement. Catalog numbers are easy to misread. [Dorman 936-528](https://www.dormanproducts.com/p-96433-936-528.aspx) is adjustable. [O’Reilly](https://www.oreillyauto.com/detail/c/dorman-oe-solutions/dorman-oe-solutions-drive-shaft-assembly-46-1-2-inch-new/doe0/936528/v/a/18879/automotive-suv-2006-toyota-land-cruiser) identifies 1,181 mm as a **compressed** length. Its similarity to the modeled rear joint spacing does not validate that spacing. Front replacements for [37140-60520](https://www.toyotapartsdeal.com/oem/toyota~shaft~assy~propeller~front~37140-60520.html) also vary by supplier and measuring convention. Verify the fitted shaft before ordering.

The intake elbow, exhaust, radiator hoses, rear heater pipes, A/C lines, fuel and steering connections, transmission cooler pipes, shift linkages and breathers bridge the moving and stationary ends. The revised [wiring](WIRING.md) follows the powertrain connectors while the cowl carrier and firewall glands stay on the body. The [oil filter](https://land-cruiser-100.guthriealexander.workers.dev/?view=oilfilter) and [drain plug](https://land-cruiser-100.guthriealexander.workers.dev/?view=drain) have separate access paths. Compare the Toyota oil-filter article and [IH8MUD discussion of the access plate](https://forum.ih8mud.com/threads/drain-plug-plate-part-nunber.1053058/).

## Checks on the assembled truck

- The [scan checks](../src/tests/scan_fit.py) verify the cover gap, reservoir and dash control locations, five brake harness ends, battery ground fit and hood stops. They also check for intersections along the revised routes.
- The [engine checks](../src/tests/engine_fit.py) verify the front mounts, cover brackets, 59 connections and supports, 43 flow overlays and nearby surfaces. They check for omitted parts and open connections after automatic fitting.
- The [cooling checks](../src/tools/check_cooling.py) cover 20 hose joints and the fan’s swept volume. Fan-tip radial clearance is about 15 mm in the model. The [oil service test](../src/tools/check_oil_access.py) samples 179 filter positions through the small opening with both large shields in place.
- The [wiring checks](../src/tests/harness_fit.py) cover 74 connection locations, 81 harness ends and 2,710 route samples. The [driveline checks](../src/tests/driveline_fit.py) cover the flange circles, 36 rotation angles and 13 rear heights. The [viewer test](../src/tests/powertrain_test.js) also exercises 17 suspension positions, seven gear selections and the service animations.

These checks verify how the illustrated parts fit together. They cannot establish clearances, hose cut lengths, manufacturing tolerances or safe working space on an actual vehicle. See the [whole-model limits](MODEL.md) and [remaining contact report](../model/clashes.csv).

## Comparing a scan of this truck

Open [Engine bay reference points](https://land-cruiser-100.guthriealexander.workers.dev/?view=baymarks). The twelve markers include the fender fasteners, upper and lower radiator attachment points, hood lock support and cowl center. Tap a dot for its coordinates. Use **Measure → Between two places** to snap to the marker centers.

1. Keep the engine off and cold. Include both inner fenders, the radiator support, the base of the windshield and a visible scale in the same scan.
2. Register the body first. On DI-3, upper-case symbols are on the vehicle’s right and lower-case on its left. The front, middle and rear fender nut pairs A/a, B/b and C/c span 1,556, 1,565 and 1,572 mm. D is the cowl center. The left lower radiator point g is an 11 × 9 mm slot in the drawing. The illustrated hole is simplified.
3. Compare the cover fasteners, oil filler, intake elbow and fan relative to that fixed body. A side photo with the rear of the cover in view helps distinguish a different cover profile from a different engine position. A bay scan alone cannot confirm the unseen driveline underneath.

The [point table](../model/measured_points.csv) uses millimeters, with X positive rearward from the front axle, Y positive to the vehicle’s left and Z positive up. Keep scan scale separate from camera perspective.
