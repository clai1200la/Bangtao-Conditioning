// User-specified Physical Therapy prescriptions, separate from strength cooldowns.
window.PHYSICAL_THERAPY_PROGRAM = {
  movements: {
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
    }
  },
  workouts: [{
    id: 'physicalTherapy', program: 'physicalTherapy', name: 'Physical Therapy', minutes: 10,
    instructions: 'Slant board · 3 sets of each exercise. Single-leg work is tracked separately for left and right.',
    blocks: [
      { id: 'pt-both', kind: 'single', rounds: 3, rest: 0, isHold: true, entries: [{exercise:'slantBothStretch', target:45, timed:true}] },
      { id: 'pt-single-stretch', kind: 'single', rounds: 3, rest: 0, isHold: true, entries: [{exercise:'slantSingleStretch', target:45, timed:true, eachSide:true}] },
      { id: 'pt-single-raise', kind: 'single', rounds: 3, rest: 0, entries: [{exercise:'slantSingleRaise', target:10, eachSide:true}] }
    ]
  }]
};
