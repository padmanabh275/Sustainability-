from prefab_ui.app import PrefabApp
from prefab_ui.components import (
    Badge, Card, CardContent, CardHeader, CardTitle, Checkbox, Column,
    H1, H2, H3, Image, Muted, Progress, Ring, Row, Tab, Tabs, Text,
)
from prefab_ui.components.charts import BarChart, ChartSeries, LineChart, PieChart, Sparkline

with PrefabApp(css_class="max-w-5xl mx-auto p-6") as app:
    with Card():
        with CardHeader():
            CardTitle('Your Battery Journey — Sample Fleet Battery')
        with CardContent():
            with Tabs(value='1_your_story'):
                with Tab('1. Your Story', value='1_your_story'):
                    with Column(gap=5):
                        with Column(gap=1):
                            H2('We analysed: Sample Fleet Battery')
                            Muted('This battery has reached end-of-life for reuse. The best path is safe disassembly and material recovery.')
                        with Row(gap=2):
                            Badge('Recycle — Recover the Materials', variant='destructive')
                            Badge('Health 61.81%', variant='default')
                        with Column(gap=1):
                            H3('What the photo showed')
                            Muted('The battery pack appears to be in good condition with no visible damage. There are no signs of swelling or corrosion, and the casing and labels are intact.')
                        with Column(gap=1):
                            H3('Why we chose this path')
                            Muted('Photo inspection shows no visible safety concerns.')
                        with Column(gap=1):
                            H3('What happens next?')
                            Muted('Follow the disassembly plan to recover lithium, cobalt, nickel, and other valuable materials.')
                with Tab('2. Battery Health', value='2_battery_health'):
                    with Column(gap=5):
                        with Column(gap=2):
                            H3('Remaining Battery Health')
                            Ring(value=61, label="61%")
                        with Column(gap=1):
                            Muted('Confidence Range')
                            H1('58.41% – 65.21%')
                            Muted('Our estimate range')
                        with Column(gap=1):
                            Muted('Charge Cycles Used')
                            H1('59.81')
                            Muted('Rated grade R')
                        with Column(gap=2):
                            H3('How health declined over time')
                            LineChart(data=[{'cycle': 121, 'health': 75.56}, {'cycle': 122, 'health': 76.31}, {'cycle': 123, 'health': 75.49}, {'cycle': 124, 'health': 75.07}, {'cycle': 125, 'health': 74.81}, {'cycle': 126, 'health': 75.04}, {'cycle': 127, 'health': 73.65}, {'cycle': 128, 'health': 73.5}, {'cycle': 129, 'health': 74.72}, {'cycle': 130, 'health': 73.5}, {'cycle': 131, 'health': 74.8}, {'cycle': 132, 'health': 73.9}, {'cycle': 133, 'health': 72.44}, {'cycle': 134, 'health': 73.33}, {'cycle': 135, 'health': 72.34}, {'cycle': 136, 'health': 73.44}, {'cycle': 137, 'health': 72.22}, {'cycle': 138, 'health': 72.83}, {'cycle': 139, 'health': 71.4}, {'cycle': 140, 'health': 71.24}, {'cycle': 141, 'health': 71.66}, {'cycle': 142, 'health': 72.3}, {'cycle': 143, 'health': 71.67}, {'cycle': 144, 'health': 71.67}, {'cycle': 145, 'health': 71.08}, {'cycle': 146, 'health': 70.34}, {'cycle': 147, 'health': 71.36}, {'cycle': 148, 'health': 70.16}, {'cycle': 149, 'health': 69.62}, {'cycle': 150, 'health': 70.4}, {'cycle': 151, 'health': 68.97}, {'cycle': 152, 'health': 69.98}, {'cycle': 153, 'health': 68.59}, {'cycle': 154, 'health': 69.36}, {'cycle': 155, 'health': 69.49}, {'cycle': 156, 'health': 68.3}, {'cycle': 157, 'health': 68.67}, {'cycle': 158, 'health': 68.37}, {'cycle': 159, 'health': 67.77}, {'cycle': 160, 'health': 67.36}, {'cycle': 161, 'health': 68.75}, {'cycle': 162, 'health': 68.34}, {'cycle': 163, 'health': 67.34}, {'cycle': 164, 'health': 68.08}, {'cycle': 165, 'health': 66.15}, {'cycle': 166, 'health': 66.93}, {'cycle': 167, 'health': 67.13}, {'cycle': 168, 'health': 66.45}, {'cycle': 169, 'health': 67.18}, {'cycle': 170, 'health': 66.48}], series=[ChartSeries(data_key='health', label='health')], x_axis='cycle', show_legend=False)
                        with Column(gap=1):
                            H3('In plain English')
                            Muted('This battery has about 61.81% of its original capacity left. This battery has reached end-of-life for reuse. The best path is safe disassembly and material recovery.')
                with Tab('3. Recommendation', value='3_recommendation'):
                    with Column(gap=5):
                        with Column(gap=1):
                            Muted('Best Use')
                            H1('Recycle')
                            Muted('Route to disassembly and material recovery.')
                        with Column(gap=1):
                            Muted('Estimated Value')
                            H1('$0')
                            Muted('If routed to second life')
                        with Row(gap=2):
                            Badge('Grade R', variant='destructive')
                        with Column(gap=1):
                            H2('Our recommendation')
                            Muted('Route to disassembly and material recovery.')
                        with Column(gap=1):
                            H3('Photo + data combined')
                            Muted('Photo inspection shows no visible safety concerns.')
                with Tab('4. Materials', value='4_materials'):
                    with Column(gap=5):
                        with Column(gap=1):
                            Muted('Carbon Footprint')
                            H1('625.0 kg CO2e')
                            Muted('From manufacturing')
                        with Column(gap=2):
                            H3('What is inside this battery?')
                            PieChart(data=[{'name': 'Lithium', 'value': 4.2}, {'name': 'Cobalt', 'value': 2.1}, {'name': 'Nickel', 'value': 8.5}, {'name': 'Aluminum', 'value': 12.0}, {'name': 'Copper', 'value': 6.5}, {'name': 'Plastics', 'value': 16.7}], data_key='value', name_key='name', show_legend=True)
                        with Column(gap=2):
                            H3('Material breakdown')
                            with Row(gap=3):
                                Text('Material')
                                Text('Weight (kg)')
                                Text('Share (%)')
                            with Row(gap=3):
                                Text('Lithium')
                                Text('4.2')
                                Text('8.5')
                            with Row(gap=3):
                                Text('Cobalt')
                                Text('2.1')
                                Text('4.2')
                            with Row(gap=3):
                                Text('Nickel')
                                Text('8.5')
                                Text('17.0')
                            with Row(gap=3):
                                Text('Aluminum')
                                Text('12.0')
                                Text('24.0')
                            with Row(gap=3):
                                Text('Copper')
                                Text('6.5')
                                Text('13.0')
                            with Row(gap=3):
                                Text('Plastics')
                                Text('16.7')
                                Text('33.3')
                with Tab('5. Recycling Plan', value='5_recycling_plan'):
                    with Column(gap=5):
                        with Column(gap=1):
                            Muted('Recovery Value')
                            H1('$319.04')
                            Muted('9 safe steps')
                        H3('Safe disassembly steps')
                        with Column(gap=2):
                            with Row(gap=3):
                                Checkbox(name="cb_20_0")
                                Text('1. Heat and separate structural adhesive (module bond) (Tool: heat gun)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_1")
                                Text('2. Remove M6 bolts (x24) (Tool: torque wrench)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_2")
                                Text('3. Remove torx screws (x12) (Tool: torque wrench)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_3")
                                Text('4. Extract module: BMS module (Tool: lifting fixture)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_4")
                                Text('5. Extract module: cooling plate (Tool: lifting fixture)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_5")
                                Text('6. Extract module: cell module A (Tool: lifting fixture)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_6")
                                Text('7. Extract module: cell module B (Tool: lifting fixture)')
                            with Row(gap=3):
                                Checkbox(name="cb_20_7")
                                Text('8. Extract module: enclosure (Tool: lifting fixture)')
                        with Column(gap=2):
                            H3('Material recovery value')
                            BarChart(data=[{'x': 'Lithium', 'y': 47.88}, {'x': 'Cobalt', 'y': 52.92}, {'x': 'Nickel', 'y': 134.64}, {'x': 'Aluminum', 'y': 29.4}, {'x': 'Copper', 'y': 50.44}, {'x': 'Plastics', 'y': 3.76}], series=[ChartSeries(data_key='y', label='y')], x_axis='x', show_legend=False)
                with Tab('6. Planet Impact', value='6_planet_impact'):
                    with Column(gap=5):
                        with Column(gap=1):
                            Muted('Environmental Benefit')
                            H1('35.7 kg CO2e')
                            Muted('Compared to making a new battery')
                        H3('Impact breakdown')
                        with Column(gap=3):
                            with Column(gap=1):
                                Text('Second-life savings')
                                Progress(value=0)
                            with Column(gap=1):
                                Text('Recycling recovery')
                                Progress(value=17)
                        with Column(gap=1):
                            H3('Why this matters')
                            Muted('Reusing or recycling batteries avoids mining new materials and reduces greenhouse gas emissions across the automotive supply chain.')
