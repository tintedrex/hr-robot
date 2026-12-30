# HR-SUP — Supplier Register

| Field | Value |
| --- | --- |
| Document ID | HR-SUP |
| Version | 0.6 |
| Status | Final |
| Date | 2026-12-30 |
| Price date | 2 Dec 2026, one piece, USD, excluding shipping and duty |
| Parent | HR-BOM v0.6, BOM AFAQ-HUM-BOM-P1-001 Rev 1 |
| Google Doc | https://docs.google.com/document/d/1U0KqpMmUFvjpDLCQ1r1dh1Q0a8sKpttU1C75jti2n2U/edit |
| Classification | Internal. Reconfirm on the order day |

Section 1 is the previous Rev 1 selection. The neck motors are two RobStride 01 units. The Gemini 336 still needs a seller. The arms and hands are OpenArm 2.0, Phase 1, from https://openarm.dev/ and they run on the Orin Nano Super. The Jetson AGX Thor is a Phase 2 purchase. A price is still required before the OpenArm purchase order. The Mid-360 package keeps the seller already recorded below. A seller that accepts returns is preferred when prices are equal.

---

## 1. Phase 1 — selected

| Item | Component | Qty | Selected | Unit USD | Extended USD | Listing |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RobStride 00 | 3 | AIFitLab | 125.00 | 375.00 | https://aifitlab.com/collections/servo-motor/products/robstride-00-motor |
| 2 | Orbbec Gemini 336L | 1 | Robotics Center | 379.00 | 379.00 | https://www.roboticscenter.ai/es/store/product/orbbec-gemini-336l |
| 3 | reSpeaker Flex XVF3800 Circular-4 | 2 | Seeed Studio | 57.99 | 115.98 | https://www.switch-science.com/products/11184 |
| 4 | Adafruit 3968 speaker | 2 | Adafruit | 4.95 | 9.90 | https://www.adafruit.com/product/3968 |
| 5 | Jetson Orin Nano Super Dev Kit | 1 | Newegg | 389.99 | 389.99 | https://www.newegg.com/p/3C6-00NN-00090 |
| 6 | WD Blue SN5000 500 GB | 1 | CDW-G | 56.85 | 56.85 | https://cdwg.com/product/wd-blue-sn580-ssd-500-gb-pcie-4.0-x4-nvme/7599379 |
| 7 | Sabrent HB-UMP3 | 1 | Newegg | 19.99 | 19.99 | https://www.newegg.com/Sabrent-Hubs/BrandSubCat/ID-8281-26 |
| 8 | CANable | 1 | Newegg (Tech Cabin) | 40.59 | 40.59 | https://www.newegg.com/p/36F-015P-000R2 |
| 9 | 22 mm NC e-stop | 1 | Walmart | 8.99 | 8.99 | https://www.walmart.com/c/kp/mushroom-stop-button |
| 10 | RobStride USB-CAN debug | 1 | Seeed Studio | 15.00 | 15.00 | https://www.seeedstudio.com/Robostride-CAN-USB-Driver-Board-p-6708.html |
| 11 | EYOU XT30 (2+2) cable | 3 | RC Drone | 12.00 | 36.00 | https://rcdrone.top/products/eyou-xt30pw-2-2-power-and-can-bus-cable-18awg-9a-daisy-chain-connection-for-planetary-robot-joint-actuators |

Phase 1 selected total: 1,447.29 USD.

### Checks before a PO

| Item | Check |
| --- | --- |
| 3 | The priced URL opens Switch Science, not seeedstudio.com. Confirm it is P/N 100005504, Circular-4, USB, without XIAO. Alternate if that page is wrong: RobotShop RB-See-1274 at 62.73 USD |
| 5 | Reconfirm the July 2026 NVIDIA price change. Alternate: Arrow 945-13766-0000-000 at 399 USD |
| 6 | The CDW-G title on the listing says SN580. The approved part is SN5000, WDS500G4B0E, PCIe NVMe 2280. If that listing is a different drive, buy any 500 GB PCIe NVMe 2280 locally and record the part |
| 7 and 5 | Both chargers are US plugs. Buy plug adapters in Pakistan |
| 8 | Do not substitute the 79.99 USD “CANable V2.0 S Pro” unless SocketCAN gs_usb at 1 Mbps is confirmed |
| 9 | The Walmart line is a category page. Confirm the exact 22 mm latching NC mushroom before paying |
| 10 | Keep this adapter after setup. It is not the runtime CAN interface |
| 11 | AIFitLab DAMIAO cable at 8 USD is backordered. Do not wait on it for the demo |

---

## 2. Phase 1 — alternates, with the listings from the workbook

Checked 2 Dec 2026. Item 4’s eBay alternate is 3 W, not the approved 5 W speaker.

| Item | Supplier | USD | Listing |
| --- | --- | --- | --- |
| 1 | RC Drone | 159 | https://rcdrone.top/products/robstride-00-qdd-14n-m-integrated-actuator-module-high-performance-robotics-joint-motor |
| 1 | Robotics Center | 185 | https://www.roboticscenter.ai/es/store/product/robstride-00 |
| 2 | RobotShop | 436 | https://www.robotshop.com/products/orbbec-gemini-336l-camera |
| 2 | RC Drone | 669 | https://rcdrone.top/products/gemini-336l |
| 3 | RobotShop RB-See-1274 | 62.73 | https://www.robotshop.com/products/respeaker-flex-xvf3800-circular-4-ai-powered-microphone-array-for-robotics-embedded-applications |
| 3 | Micro Center | not shown | https://www.microcenter.com/product/713938/respkrflexxvf3800circ4 |
| 4 | eBay, 40 mm 3 W 4 Ω | 7.13 | https://www.ebay.com/itm/397486993166 |
| 4 | Newegg 2-pack, per piece | 5.995 | https://www.newegg.com/almocn-no-portable-speaker-2-0/p/19S-08G9-00BH6 |
| 5 | Arrow 945-13766-0000-000 | 399 | https://www.arrow.com/en/products/945-13766-0000-000/nvidia.html |
| 5 | SparkFun | out of stock | https://www.sparkfun.com/products/22098 |
| 6 | CDW, backordered, SN5000 | 56.99 | https://m.cdw.com/product/wd-blue-sn5000-wds500g4b0e-00cnz0-ssd-500-gb-pcie-4.0-x4-nvme/8248923 |
| 6 | Arvutitark | 39.90 EUR | https://arvutitark.ee/en/pc-components/hard-drives-hddssd/pooljuhtkettad-ssd/wd-blue-sn5000-nvme-ssd-500gb-m2-1383378 |
| 7 | Staples | 20.41 | https://www.staples.com/product_IM1ZY2885 |
| 7 | SHI | 23 | https://www.shi.com/product/30496948/Sabrent-HB-UMP3-Hub |
| 8 | Newegg RH-02 PLUS | 45.99 | https://www.newegg.com/p/3C6-018V-01CY3 |
| 8 | Newegg CANable V2.0 S Pro | 79.99 | https://www.newegg.com/p/0J2-0788-00973 |
| 9 | Zoro Dayton 30G254 | 17.99 | https://www.zoro.com/dayton-emergency-stop-push-button-22-mm-1no1nc-red-30g254/i/G4985583/ |
| 9 | Zoro Dayton 30G249 | 20.19 | https://www.zoro.com/dayton-emergency-stop-push-button-22-mm-1nc-red-30g249/i/G4985565 |
| 10 | OpenELAB | 19.55 EUR | https://openelab.io/products/robstride-can-to-usb-debugging-module |
| 10 | Pakronics | 33.95 AUD | https://www.pakronics.com.au/products/robstride-usb-to-can-adapter-module-type-c-offical-gui-debug-tool-support-ss100012096 |
| 11 | AIFitLab DAMIAO, backordered | 8 | https://aifitlab.com/products/damiao-motor-connection-cable |

---

## 3. Local suppliers

| Part | Note |
| --- | --- |
| Mean Well LRS-350-48 | Buy in Pakistan. The workbook names megatronics.pk as an example, not as a priced line |
| Contactor, MCB, fuses, diode, TVS, capacitor, 120 Ω, wire, terminals, plug adapters | Local electrical trade. Ratings are in HR-BOM section 2 and on the wiring diagram |
| Head shell and test stand | Project-built. No supplier |

---

## 4. Deferred

| Item | Selected listing | Unit USD | Alternate |
| --- | --- | --- | --- |
| Jetson AGX Thor Developer Kit | NVIDIA Marketplace, 5,499 | 5,499 | https://marketplace.nvidia.com/en-us/enterprise/robotics-edge/jetson-thor-developer-kit/ |
| Jetson AGX Thor, alternate | Waveshare, 6,629 | 6,629 | https://www.waveshare.com/product/ai/boards-kits/jetson-orin/jetson-agx-thor-developer-kit.htm |
| Livox Mid-360 | RC Drone, 1,091.80 | 1,091.80 | https://rcdrone.top/products/livox-mid-360-lidar |
| Livox Mid-360, alternate | eBay HK | 1,247 and 1,749 | https://www.ebay.com/itm/396765635864 and https://www.ebay.com/itm/376348539042 |
| M12 to RJ45 cable | Newegg ZBLZGP, 50.99 | 50.99 | https://www.newegg.com/p/3C6-018V-02Z87 |
| Mean Well DDR-60L-24 | Bravo Electro, 32.43 | 32.43 | https://www.bravoelectro.com/ddr-60l-24.html |

Arrow’s older Thor listing at 3,499 USD is not the current list. Alvin’s Cables is 109.99 USD and DRRI is 99.18 USD for the LiDAR cable. Master Electronics is 33.30 USD and Future Electronics is 34.97 USD for the DDR-60L-24.

OpenArm is the Phase 1 arm and hand supplier. The price is still open. Torso machining and the legs are Phase 2 and have no supplier yet. The leg quote is required before the torso design is released.

---

## 5. Computers that were not selected

| Board | Role in the plan | Lowest USD seen |
| --- | --- | --- |
| Jetson Orin Nano Super | Phase 1. Selected | 389.99 |
| Jetson Orin NX 16 GB | Not used | 969.99 |
| Jetson AGX Thor | Phase 2. Replaces the Nano for everything | 5,499 |

Adding the NX instead of the Nano would put the Phase 1 head at 2,027.29 USD. That option was not selected.

---

## 6. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-12-05 | Register from BOM Rev 1 and Build Plan v5 appendix |
| 0.2 | 2026-12-06 | Rev 1 sellers kept. Gemini 336, Damiao, and RobStride 01 have no selected listing yet |
| 0.3 | 2026-12-06 | OpenArm is the selected arm and hand supplier. Price still open |
| 0.4 | 2026-12-06 | Neck supplier path is RobStride 01 only. OpenArm is Phase 1. Thor is Phase 2 |
| 0.5 | 2026-12-06 | Thor moves into Phase 1 with the OpenArm arms. Nano remains the head computer |
| 0.6 | 2026-12-30 | The Thor moves back to Phase 2. The Nano is the Phase 1 computer |
