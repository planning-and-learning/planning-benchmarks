;; The execution of mobile applications requires a proper configuration
;; of mobile network components. This domain is modeled with 
;; resources of mobile network components and negotiation of MAC.
;; Applicable for 10 applications. The duration of an action is modeled
;; via the time predicate. The duration varies for each application and
;; module.

;; Intra-application constraint: yes
;; Inter-application constraint: no
;; Roman Englert, Stefan Edelkamp, November 2003

(define (domain incompatibel-application-configuration)
 (:requirements :strips :durative-actions :numeric-fluents :typing)
 (:types application agent mobile list message network - object)
 (:predicates 	
		;; TRM
		;; application A-new is started in mobile M
        (initiated ?a-new - application ?m - mobile)
		;; defines quality of service classes. here two params
		;; are applied: maximum delay of next data paket ML and
		;; data paket size PDU (paket data unit)
        (qos-params ?a-new - application ?l - list)
		;; the execution of application A-new in mobile M
		;; requires eg. Acp percent cpu usage
	(trm-ok ?a-new - application ?m - mobile ?l - list)
		;; CT
	(ct-ok ?a-new - application ?m - mobile ?l - list)
		;; AM
		;; provides location of M via the HLR/ VLR
	(location ?m - mobile)
		;; user/ mobile M is known correctly, MSISDN etc.
	(authentification ?m - mobile)
	(am-ok ?a-new - application ?m - mobile ?l - list)
		;; AEEM
	(aeem-ok ?a-new - application ?m - mobile ?l - list ?a - agent)
		;; RRC
		;; required physical channels N of mobile can be
		;; mapped to logical channels of network; N is
		;; provided by the TRM in the mobile
		;; (required-channels ?A-new - application ?M - mobile ?N)
	(rrc-ok ?a-new - application ?m - mobile ?l - list ?a - agent)
		;; RAB
	(rab-ok ?a-new - application ?m - mobile ?l - list ?a - agent)
		;; AEEI
	(aeei-ok ?a-new - application ?m - mobile ?l - list ?a - agent)
		;; BS
	(message-trm ?m - mobile ?ms - message)
	(message-aeei ?a-new - application ?ms - message)
	(iu-bearer ?a-new - application ?m - mobile ?l - list)
	(bs-ok ?a-new - application ?m - mobile ?l - list ?a - agent)
	(begin-init ?a - agent)
	(begin-aeei ?a - agent)
 )	
 (:functions	
        (app-cpu ?a-new - application ?m - mobile)
	(app-display ?a-new - application ?m - mobile)
	(app-keyboard ?a-new - application ?m - mobile)
	(app-energy ?a-new - application ?m - mobile)
	(app-channels ?a-new - application ?m - mobile)

	(list-pdu ?l - list)
	(list-ml ?l - list)

	(time-trm ?a-new - application) 
	(time-ct ?a-new - application) 
	(time-am ?a-new - application)  
	(time-aeem ?a-new - application) 
	(time-rrc ?a-new - application)
	(time-rrc-negotiation ?a-new - application) 
	(time-rab ?a-new - application)  
	(time-aeei ?a-new - application)  
	(time-bs ?a-new - application)  

	;; TRM
	(max-mobile-cpu)	;; availability in per cent
	(max-d-available)	;; partition of the display, e.g. ticker
	(max-k-available)	;; keyboard in use, e.g. game
	(max-e-load)		;; energy
	(max-mobile-channels-available)
	;; CT
	(max-num-mobiles)	;; tractable by a node B
	(max-num-calls)		;; mobile network load for a node B
	(max-mobile-storage)	;; S(IM)AT
	;; RRC
	(max-logical-channels)	;; num logical channels available in the CN
	(max-cell-update)	;; report UE location into RNC (required only once)
	(max-handover)		;; inter-frequencies required
	(max-active-set-up)	;; update connection		
	;; AEEI
	(max-ggsn-bitrate)	;; capacity (kbit/s)
	(max-no-pdp)	;; packet data protocols per subscriber/ mobile
	(max-no-apn)	;; access point names (APN) per mobile

	;; TRM
	(has-mobile-cpu)	;; availability in per cent
	(has-d-available)	;; partition of the display, e.g. ticker
	(has-k-available)	;; keyboard in use, e.g. game
	(has-e-load)		;; energy
	(has-mobile-channels-available)
	;; CT
	(has-num-mobiles)	;; num. of tractable mobiles by a node B
	(has-num-calls)		;; mobile network load for a node B
	(has-mobile-storage)	;; S(IM)AT
	;; RRC
	(has-logical-channels)	;; num logical channels available in the CN
	(has-cell-update)	;; report UE location into RNC (required only once)
	(has-handover)		;; inter-frequencies required
	(has-active-set-up)	;; update connection		
	;; AEEI
	(has-ggsn-bitrate)	;; capacity (kbit/s)
	(has-max-no-pdp)	;; packet data protocols per subscriber/ mobile
	(has-max-no-apn)	;; access point names (APN) per mobile
 )	


(:durative-action flaw
 :parameters
        (?a-new - application ?m - mobile ?l - list ?a - agent)
 :duration (= ?duration 4) 
 :condition
    (and
        (at start (initiated ?a-new ?m))
        (at start (qos-params ?a-new ?l))
        (at start (trm-ok ?a-new ?m ?l))
    )
 :effect
   (and
     (at end (rab-ok ?a-new ?m ?l ?a))
     (at start (not (initiated ?a-new ?m)))
  )
)

(:durative-action trm
 :parameters 
	(?a-new - application ?m - mobile ?l - list)
 :duration
        (= ?duration (time-trm ?a-new))
 :condition 
    (and 	
	(at start (initiated ?a-new ?m))
	(at start (qos-params ?a-new ?l))
	(at start (<= (has-mobile-cpu) 
                      (- (max-mobile-cpu) (app-cpu ?a-new ?m))))
	(at start (<= (has-d-available) 
                      (- (max-d-available) (app-display ?a-new ?m))))
	(at start (<= (has-k-available) 
                      (- (max-k-available) (app-keyboard ?a-new ?m))))
	(at start (<= (has-e-load) 
                      (- (max-e-load) (app-energy ?a-new ?m))))
	(at start (<= (has-mobile-channels-available) 
                      (- (max-mobile-channels-available) 
                         (app-channels ?a-new ?m))))
    )
  :effect 
    (and
        (at end (trm-ok ?a-new ?m ?l))
        (at start (increase (has-mobile-cpu) (app-cpu ?a-new ?m)))
        (at end (decrease (has-mobile-cpu) (app-cpu ?a-new ?m)))
	(at start (increase (has-d-available) (app-display ?a-new ?m)))
	(at end (decrease (has-d-available) (app-display ?a-new ?m)))
	(at start (increase (has-k-available) (app-keyboard ?a-new ?m)))
	(at end (decrease (has-k-available) (app-keyboard ?a-new ?m)))
	(at start (increase (has-e-load) (app-energy ?a-new ?m)))
	(at end (decrease (has-e-load) (app-energy ?a-new ?m)))
	(at start (increase (has-mobile-channels-available) 
			(app-channels ?a-new ?m)))
	(at end (decrease (has-mobile-channels-available) 
			(app-channels ?a-new ?m)))
   )

)



(:durative-action ct
 :parameters (?a-new - application ?m - mobile ?l - list)
 :duration (= ?duration (time-ct ?a-new))
 :condition 
  (and 	
    (at start (trm-ok ?a-new ?m ?l))
    (at start (qos-params ?a-new ?l))
    (at start (< (has-num-mobiles) (max-num-mobiles)))
    (at start (< (has-num-calls) (max-num-calls)))
  )
 :effect 
  (and	
    (at start (increase (has-num-mobiles) 1))
    (at end (decrease (has-num-mobiles) 1))
    (at start (increase (has-num-calls) 1))
    (at end (decrease (has-num-calls) 1))
    (at end (ct-ok ?a-new ?m ?l))
  )
)


(:durative-action am
 :parameters (?a-new - application ?m - mobile ?l - list)
 :duration (= ?duration 0)
 :condition 
   (and	(at start (ct-ok ?a-new ?m ?l))
	(at start (location ?m))
	(at start (authentification ?m))
   )
 :effect 
   (and 
        (at end (am-ok ?a-new ?m ?l))
   )
)

(:durative-action aeem
 :parameters (?a-new - application ?m - mobile ?l - list ?a - agent)
 :duration (= ?duration (time-aeem ?a-new))
 :condition 
   (and
     (at start (am-ok ?a-new ?m ?l))
     (at start (<= (has-mobile-storage) (- (max-mobile-storage) 10)))
     (at start (begin-init ?a))
   )
 :effect 
   (and 
     (at start (increase (has-mobile-storage) 10))
     (at end (decrease (has-mobile-storage) 10))
     (at end (aeem-ok ?a-new ?m ?l ?a))
   )
)


(:durative-action rrc
 :parameters (?a-new - application ?m - mobile ?l - list ?a - agent)
 :duration (= ?duration (time-rrc ?a-new))
 :condition 
   (and
	(at start (ct-ok ?a-new ?m ?l))
	(at start (aeem-ok ?a-new ?m ?l ?a))
	(at start (<= (has-logical-channels) 
		      (- (max-logical-channels) (app-channels ?a-new ?m))))
	(at start (<= (has-cell-update) 
		      (- (max-cell-update) 2)))
	(at start (< (has-handover) 
		      (max-handover)))
	(at start (< (has-active-set-up) 
		      (max-active-set-up)))

   )
 :effect 
   (and 
	(at start (increase (has-logical-channels) 
			    (app-channels ?a-new ?m)))
	(at end (decrease (has-logical-channels) 
			    (app-channels ?a-new ?m)))
	(at start (increase (has-cell-update) 2)) 
	(at end (decrease (has-cell-update) 2)) 
        (at start (increase (has-handover) 1))
        (at end (decrease (has-handover) 1))
        (at start (increase (has-active-set-up) 1))
        (at end (decrease (has-active-set-up) 1))
	(at end (rrc-ok ?a-new ?m ?l ?a))
   )
)

(:durative-action rab
 ;; future: in case of insufficient RB negotiation with AM (UTRAN and mobile)
 :parameters (?a-new - application ?m - mobile ?l - list ?a - agent)
 :duration (= ?duration (time-rab ?a-new))
 :condition (at start (rrc-ok ?a-new ?m ?l ?a)) 
 :effect
   (and 
     (at end (rab-ok ?a-new ?m ?l ?a))
  )
)


(:durative-action aeei
 :parameters (?a-new - application ?m - mobile ?l - list ?a - agent)
 :duration (= ?duration (time-aeei ?a-new))
 :condition 
     (and 
	(at start (rab-ok ?a-new ?m ?l ?a))
	(at start (<= (has-ggsn-bitrate) 
                      (- (max-ggsn-bitrate) 128)))
	(at start (< (has-max-no-pdp) 
		      (max-no-pdp)))
	(at start (< (has-max-no-apn) 
		      (max-no-apn)))
	(at start (begin-aeei ?a))
     )
 :effect 
   (and	
      (at end (aeei-ok ?a-new ?m ?l ?a))
      (at start (increase (has-ggsn-bitrate) 128))
      (at end (decrease (has-ggsn-bitrate) 128))
      (at start (increase (has-max-no-pdp) 1))
      (at end (decrease (has-max-no-pdp) 1))
      (at start (increase (has-max-no-apn) 1))
      (at end (decrease (has-max-no-apn) 1))
   )
)


(:durative-action bs
 :parameters (?a-new - application ?m - mobile ?l - list ?ms1 ?ms2 - message ?a - agent) 
 :duration (= ?duration (time-bs ?a-new))
 :condition 
     (and	
	(at start (initiated ?a-new ?m))
	(at start (aeei-ok ?a-new ?m ?l ?a))
	(at start (qos-params ?a-new ?l))
	(at start (message-trm ?m ?ms1))
	(at start (message-aeei ?a-new ?ms2))
     )
 :effect 
    (and 	
	(at end (iu-bearer ?a-new ?m ?l))
        (at end (bs-ok ?a-new ?m ?l ?a))
    )
)


) ;; end define domain


