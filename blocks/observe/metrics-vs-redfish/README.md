# Block · observe/metrics-vs-redfish
Status: prototype · Features: F5, F6 · Since: P09 · **MODEL power, emulated BMC, not real hardware**

## In plain words
The BMC reports the model rack's power in two places: the monitoring page (OpenMetrics, E40) and the standard Redfish interface. This block checks that both tell the same story: the current power agrees within a small margin and the power limit Redfish shows is the cap the BMC set during the surge.

## What happens inside
Starts `sentinel-power-sensors` on the BMC (it publishes the model's power as an OpenBMC `Sensor.Value` with purpose `TotalPower` and a `Control.Power.Cap`, plus a chassis, all read-only), waits until `/redfish/v1/Chassis/chassis/EnvironmentMetrics` shows `PowerWatts`, reads it again, and compares with the reading `observe/metrics-check` left in this run. The margin is 5 % or 15 W, whichever is larger.

## Honest limits
Both numbers come from the same model, so this proves the plumbing (model, exporter, D-Bus, bmcweb) agrees, not that any meter is right. Redfish shows the limit as read-only; it cannot set the cap (the Coordinator does). Energy is compared between the exporter and the model's own counter (P09 deviation 13): the page is scraped between two direct reads of the model, and its energy must lie between them, widened by the same percentage. Redfish `EnergykWh` is not published, so Redfish takes no part in the energy check.

## Requires / provides
Requires `metrics.checked` and `power.model`; provides `metrics.matches`.

## How it is verified
Unit tests here; story E40b.
