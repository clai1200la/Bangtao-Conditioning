const days = [
  ['Peach Power','Glutes, legs & core', [[0],[1],[2],[3]]],
  ['Strong & Sweet','Back, arms & core', [[4],[5],[6],[7,8],[9]]],
  ['Glow & Grow','Legs, shoulders & core', [[10],[11],[12,13],[14]]]
]
const moves = [
  ['Barbell Romanian deadlift',12,'Start with a light training bar against your thighs. Keep your knees soft.','Push your hips back, sliding the bar close to your legs until your hamstrings stretch.','Press through your feet and stand tall. Stop the descent before your back rounds.'],
  ['Barbell hip thrust',15,'Anchor a bench. Rest your shoulder blades against its edge and pad a light bar across your hips.','Plant your feet so your shins are vertical at the top. Push through your heels.','Squeeze your glutes until hips and shoulders line up. Lower slowly without arching your back.'],
  ['Leg press',15,'Set the safety stops. Keep your hips and back on the pad and feet shoulder-width apart.','Bend your knees in line with your toes. Stop before your pelvis starts to roll up.','Press through your whole foot. Keep a slight bend at the top.'],
  ['Dead bug',10,'Lie on your back, arms up, knees over hips and bent to 90°.','Exhale and reach the named leg and opposite arm away from you.','Return slowly. Shorten your reach if your lower back lifts.'],
  ['Lat pulldown',15,'Secure the thigh pad and hold the bar just wider than your shoulders.','Sit tall and drive your elbows down, bringing the bar toward your upper chest.','Let the bar rise slowly. Avoid rocking or pulling behind your head.'],
  ['Seated cable row',15,'Brace both feet with knees soft. Sit tall and hold the close grip handle.','Draw your elbows back, bringing the handle toward your lower ribs.','Extend your arms slowly without leaning back or shrugging.'],
  ['Machine chest press',15,'Set the seat so handles line up with mid-chest. Plant your feet.','Keep shoulders down and press forward with wrists straight.','Return under control. Stop before your shoulders roll forward.'],
  ['Dumbbell curls',12,'Stand tall with light dumbbells, palms forward and elbows by your sides.','Curl both weights toward your shoulders without swinging.','Lower slowly, keeping your upper arms still.'],
  ['Rope triceps pushdown',12,'Attach a rope to a high pulley. Tuck your elbows close to your ribs.','Straighten your arms and split the rope ends toward either hip.','Bend back to about 90° slowly. Keep your shoulders still.'],
  ['Forearm plank',25,'Place elbows under shoulders and extend your legs. Use your knees for an easier hold.','Keep a straight line from your head to heels or knees. Breathe steadily.','Keep your ribs down. End the hold if your hips start to sag.'],
  ['Goblet squat',15,'Hold one light dumbbell close to your chest. Turn toes out slightly.','Sit down between your hips, keeping heels planted and knees tracking over toes.','Push the floor away to stand. Use a comfortable depth.'],
  ['Reverse lunge',10,'Start without weights. Hold a rail for balance if needed.','Keep the named foot in front and step back with the other. Lower both knees comfortably.','Push through the front foot to return. Keep the front knee in line with your toes.'],
  ['Dumbbell lateral raise',12,'Hold very light dumbbells by your sides with elbows soft.','Raise both arms out to the sides to shoulder height or just below.','Lower slowly without shrugging or swinging.'],
  ['Bent-over rear delt fly',12,'Hinge forward with a neutral back and soft knees. Let light dumbbells hang.','Open your arms out wide, keeping elbows slightly bent.','Lower slowly. Avoid lifting your chest or using momentum.'],
  ['Reverse crunch',12,'Lie on your back with knees bent and arms beside you. Bring knees over hips.','Exhale and gently curl your tailbone off the mat toward your ribs.','Lower slowly to the mat. Keep the curl small and avoid swinging your legs.'],
  ['Stair machine',1200,'Step on carefully, locate the stop control and select a low speed.','Stand tall, place each foot securely and use the rails lightly for balance.','Choose a pace where you can talk. Slow down or stop early when needed.']
].map(([name,target,...guide],id)=>({name,target,guide,sided:[3,11].includes(id),timed:[9,15].includes(id),weighted:![3,9,11,14,15].includes(id)}))

const focusTips = [
  'Learn the movements. Pick a weight that leaves a few reps in reserve.',
  'Keep the same weights and make each lowering phase slow and steady.',
  'Aim for smooth final reps. Take extra rest whenever you need it.',
  'If every set feels easy, try the smallest weight increase on one move.'
]

function sequence(day, sets) {
  const steps = []
  for (const group of days[day][2]) {
    for (let round=1; round<=sets; round++) {
      for (const id of group) {
        for (const side of moves[id].sided ? ['Left','Right'] : ['']) {
          steps.push({id,round,side,pair:group.length>1})
        }
      }
      steps.at(-1).rest = true
    }
  }
  steps.push({id:15})
  return steps
}
