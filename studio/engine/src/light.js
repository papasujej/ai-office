// Named light and weather moods. Bright by default (target brightness about .64); night is saturated blue, never dark grey.
//  hemi [sky, ground, power]  key [colour, power, direction]  fog [colour, density]  grade: exposure, saturation, gain, lift
const SKY={day:{top:'#3f8fd6',low:'#d3e9ee',cloud:'#fbf6ea'},gold:{top:'#3f86c8',low:'#ffe3b8',cloud:'#ffe9c6'},sunset:{top:'#6a4a8c',low:'#ff9a55',cloud:'#ff9f78',clouds:20},dawn:{top:'#7a9fd0',low:'#ffd2a6',cloud:'#ffe0cc'},night:{top:'#16275e',low:'#4a63a8',stars:1,cloud:'#3b4f92',clouds:10},rain:{top:'#4a5f7c',low:'#93a9b8',cloud:'#7d92a6',clouds:30},overcast:{top:'#8ea6b8',low:'#d6dfe0',cloud:'#e6ebea',clouds:28},desert:{top:'#58a8cf',low:'#f6e6bd',cloud:'#fff3dc',clouds:8},space:{top:'#090a24',low:'#241a4e',stars:2.4}};
export const LIGHTS={
 day:{sky:SKY.day,hemi:['#dcecff','#c9b193',1.55],key:['#fff2d8',2.6,[-4,7,5]],fog:['#cfe3ea',.011],exp:1,sat:1.14},
 gold:{sky:SKY.gold,hemi:['#e6ecf6','#b08a74',1.4],key:['#ffd9a0',2.6,[-6,4.6,5]],fog:['#f4dcb8',.011],exp:1,sat:1.14},
 sunset:{sky:SKY.sunset,hemi:['#d3c0ea','#8a6078',1.55],key:['#ffb27c',2.3,[-6,2.8,4]],fog:['#e8a99a',.014],exp:1.03,sat:1.06},
 dawn:{sky:SKY.dawn,hemi:['#e9dcf4','#b98a76',1.4],key:['#ffd9ac',2.6,[6,3.8,4]],fog:['#f3cfb4',.016],exp:1,sat:1.12},
 night:{sky:SKY.night,hemi:['#7f97e8','#4c4b86',1.75],key:['#a9c0ff',1.7,[-4,6,4]],fog:['#3d5196',.018],exp:1.1,sat:1.16,moon:1},
 rain:{sky:SKY.rain,hemi:['#b6cbe0','#6d7284',1.55],key:['#d4e4f4',1.3,[3,7,4]],fog:['#8ca3b4',.03],exp:1.02,sat:1.08},
 overcast:{sky:SKY.overcast,hemi:['#eef4f6','#a49c94',1.8],key:['#ffffff',1.2,[-3,8,4]],fog:['#d2dcdd',.018],exp:.98,sat:1.1},
 desert:{sky:SKY.desert,hemi:['#fff2d8','#d0a878',1.5],key:['#fff0c8',3,[-5,6,4]],fog:['#f2e2bc',.011],exp:1,sat:1.1},
 space:{sky:SKY.space,hemi:['#8a86e0','#4a3a7a',1.2],key:['#fff2dc',3,[-5,5,4]],fog:['#1c1640',.004],exp:1.02,sat:1.14},
 // interiors: a soft key from the camera side, warm or cool practicals added by the set
 room:{sky:SKY.day,hemi:['#fff1dc','#b08a72',1.65],key:['#fff0d4',2.1,[-3,6,6]],fog:['#e6cfae',.012],exp:1,sat:1.14},
 lamp:{sky:SKY.night,hemi:['#ffd7a6','#6d4a5a',1.2],key:['#ffce8c',1.7,[-2.5,6,4]],fog:['#8a5a52',.018],exp:1.04,sat:1.14},
 cool:{sky:SKY.overcast,hemi:['#d4e8f2','#7e8c9c',1.6],key:['#ecf7ff',2,[3,6,5]],fog:['#a8c0ca',.014],exp:1,sat:1.12},
 dim:{sky:SKY.night,hemi:['#8fa4dc','#5a4c74',1.25],key:['#ffdca4',1.25,[-3,7,3]],fog:['#3f4570',.03],exp:1.1,sat:1.14},
 neon:{sky:SKY.night,hemi:['#c08af0','#3c4a8c',1.4],key:['#ff9ad0',1.5,[-4,5,5]],fog:['#5a3f94',.022],exp:1.08,sat:1.2},
 stage:{sky:SKY.night,hemi:['#ffdfb8','#7a3c4c',1.15],key:['#fff0cc',2.7,[0,8,5]],fog:['#6e3444',.016],exp:1.04,sat:1.16}};
