export const POLICIES_MESSAGE = {
	TITLE: "Policy comparison",
	SUBTITLE: "Fixed assignment against dynamic dispatch, on the same simulated shifts",
	RUNNING: "Simulating shifts",
	PENDING: "Waiting to start the simulation",
	FAILED: "The simulation could not finish.",
	METHOD: "Method",
	METHOD_NOTE:
		"Each policy runs the same replicated 12-hour shifts with common random numbers: the same breakdowns, load times and payload draws. Bars show the mean with a 95% confidence interval.",
	DIFFERENCES: "Paired differences against fixed assignment",
	ABLATION: "What fuel scheduling and ramp control add to dynamic dispatch",
	ABLATION_NOTE:
		"Each mechanism switched on alone and together, as paired differences against dynamic dispatch on the same synthetic shifts.",
	POLICY: "Policy",
	KPI: "Measure",
	DIFFERENCE: "Difference",
	INTERVAL: "95% interval",
	VERDICT: "Verdict",
	CONCLUSIVE: "Clear difference",
	INCONCLUSIVE: "Inconclusive",
	REPLICATIONS: "replications",
	TRUCKS: "trucks",
	HOURS: "h shifts",
	SEED: "seed",
	HONEST:
		"The shift-change practice pushes part of its refuelling into the next shift, which a single simulated shift does not count.",
} as const;
