// User-specified Physical Therapy prescriptions, separate from strength cooldowns.
window.PHYSICAL_THERAPY_PROGRAM = {
  movements: {
    // Keep the original guides available for earlier prescriptions.
    slantBothStretch: {
      name: 'Slant-board calf stretch · both legs',
      guidePanels: [{panel:0, label:'Both legs · heels on the board'}],
      guide: 'Use a stable slant board and hold a solid support for balance. Place both feet on the board together, with heels supported. Hold the calf stretch for 45 seconds. Follow your physical therapist’s guidance for board angle and knee position.'
    },
    slantSingleStretch: {
      name: 'Single-leg slant-board calf stretch',
      guidePanels: [{panel:1, label:'One leg · heel on the board; repeat on the other side'}],
      guide: 'Hold a solid support for balance. Place the working foot on the stable slant board and hold the calf stretch for 45 seconds. Track the left and right legs separately. Follow your physical therapist’s guidance for board angle and knee position.'
    },
    slantSingleRaise: {
      name: 'Single-leg slant-board calf raise',
      guidePanels: [{panel:2, label:'Start · heel lowered onto the board'}, {panel:3, label:'Raise · heel lifted, forefoot stays on the board'}],
      guide: 'Hold a solid support for balance and place the working foot on the stable slant board. Raise the heel and lower with control for 10 repetitions. Track the left and right legs separately. Follow your physical therapist’s prescribed range of motion.'
    },
    heelRaiseSlow: {
      name: 'Single-leg heel raise · slant board',
      guidePanels: [{panel:2, label:'Start · heel lowered onto the board'}, {panel:3, label:'Raise · heel lifted, forefoot stays on the board'}],
      guide: 'Hold a wall or sturdy support for balance. Stand on the working leg on the slant board. Tighten your glutes and thigh to keep the knee straight. Lift the heel slowly through your full ankle range, then take 5 seconds to lower it. Repeat 10 times. The timer cues one lowering phase. Check Done after the full set.'
    },
    floorHeelRaise: {
      name: 'Single-leg heel raise · flat floor',
      guidePanels: [{file:'floor-raise-0.webp', label:'Start · heel lowered to the floor'}, {file:'floor-raise-1.webp', label:'Raise · heel lifted, ball of the foot on the floor'}],
      guide: 'Stand on a flat floor and use a wall or sturdy support for balance. Lift the other foot. Keep your working knee straight and tighten your thigh and glutes. Rise slowly onto the ball of your foot, then take 5 seconds to lower your heel to the floor. Repeat 10 times. The timer cues one lowering phase. Check Done after the full set.'
    },
    wallCalfBent: {
      name: 'Wall calf stretch · knee bent',
      guidePanels: [{stance:3, label:'Back knee bent · use your slant board for this stretch'}],
      guide: 'Place both hands on the wall. Step the working foot back onto the slant board with toes straight ahead and heel down. Keep the back knee bent as you shift forward. Hold for 30 seconds. Feel the stretch low in the calf above the ankle. Stop if you feel pain or pinching at the front of the ankle.'
    },
    wallCalfStraight: {
      name: 'Wall calf stretch · knee straight',
      guidePanels: [{stance:2, label:'Back knee straight · use your slant board for this stretch'}],
      guide: 'With hands on the wall, step the working foot back onto the slant board. Keep the back knee straight, heel down and toes pointing forward. Lean forward gently for 30 seconds. Feel the stretch below the knee in the calf. Stop if you feel pain or pinching at the front of the ankle.'
    },
    bandInversion: {
      name: 'Seated ankle inversion · band',
      guidePanels: [{file:'ankle-inversion.webp', label:'Cross the working ankle over the opposite knee'}],
      guide: 'Sit and anchor the green loop under the foot on the floor. Cross the working ankle over the other knee. Loop the band around the working foot so it pulls downward. Turn the foot up and inward against the band, then return slowly without letting it snap back. Feel the inside of the ankle working.'
    },
    bandEversion: {
      name: 'Ankle eversion · band',
      guidePanels: [{file:'ankle-eversion.webp', label:'Use the other foot as an anchor and turn the working foot outward'}],
      guide: 'Place the green loop around the forefeet. Use the other foot to pull toward the inside of the working ankle. Turn the working foot outward slowly, like a windshield wiper. Resist the pull as you return to the start. Feel the outside of the calf working.'
    }
  },
  workouts: [{
    id: 'physicalTherapy', program: 'physicalTherapy', name: 'Physical Therapy', minutes: 22,
    instructions: '3 sets per exercise. Do the two wall stretches daily and do heel raises 4 times a week. Follow your therapist’s schedule for the green band. Track both legs together for the 45-second stretch and individual sides separately.',
    blocks: [
      { id: 'pt-single-raise', kind: 'single', rounds: 3, rest: 0, entries: [{exercise:'floorHeelRaise', target:10, eachSide:true, lowering:5, note:'4 times a week · Keep the knee straight. Lower for 5 seconds on every rep.'}] },
      { id: 'pt-bent', kind: 'single', rounds: 3, rest: 0, isHold:true, entries: [{exercise:'wallCalfBent', target:30, timed:true, eachSide:true, note:'Daily · Slant board · Keep the back knee bent.'}] },
      { id: 'pt-straight', kind: 'single', rounds: 3, rest: 0, isHold:true, entries: [{exercise:'wallCalfStraight', target:30, timed:true, eachSide:true, note:'Daily · Slant board · Keep the back knee straight.'}] },
      { id: 'pt-both', kind: 'single', rounds: 3, rest: 0, isHold:true, entries: [{exercise:'slantBothStretch', target:45, timed:true, note:'Both feet together on the slant board · One timer per set.'}] },
      { id: 'pt-inversion', kind: 'single', rounds: 3, rest: 0, entries: [{exercise:'bandInversion', target:10, eachSide:true, note:'Green loop band · Turn inward and control the return.'}] },
      { id: 'pt-eversion', kind: 'single', rounds: 3, rest: 0, entries: [{exercise:'bandEversion', target:10, eachSide:true, note:'Green loop band · Turn outward and control the return.'}] }
    ]
  }]
};
