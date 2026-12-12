(define (domain rtam)
(:requirements :strips :durative-actions :numeric-fluents :typing)
  (:types
    ambulance - vehicle
    police_car - vehicle
    tow_truck - vehicle
    fire_brigade - vehicle
    acc_victim - subject
    vehicle - subject
    car - subject
    city_location - location
    city - location
    accident_location - city_location
    hospital - city_location
    police_station - city_location
    garage - city_location
    fire_station - city_location
    route
    accident
    location - object
    subject - object)

  (:predicates
    (at ?physical_obj1 - subject ?location1 - location)
    (available ?vehicle1 - vehicle)
    (busy ?vehicle1 - vehicle)
    (waiting ?subject1 - subject)
    (certified ?subject1 - subject)
    (aided ?subject1 - acc_victim)
    (uncertified ?subject1 - subject)
    (delivered ?subject1 - subject)
    (loaded ?subject1 - subject ?vehicle1 - vehicle)
    (identified ?accident1 - accident)
    (vehicle_involve ?vehicle1 - vehicle)
    (connects ?route1 - route ?location1 - location ?location2 - location)
    (in_city ?location1 - location ?city1 - city)
    (route_available ?route1 - route)
    (trapped ?hum - acc_victim)
    (untrapped ?hum - acc_victim)
    (on_fire ?car_acc - car)
    (off_fire ?car_acc - car)
  )

(:functions 
          ; (distance ?O - location ?L - location)
           (route-length ?o - route)
	 ;  (confirmation-time)
	 ;  (firstaid-time)
	   (speed ?v - vehicle)
	 ;  (loading-time)
	 ;  (loading-time-car)
         ;  (unloading-time)
         ;  (delivery-time)
	 ;  (untrapping-time)
	 ;  (extinguishing-time)
            )

  (:durative-action confirm_accident
       :parameters (?v - police_car ?p - subject ?a - accident_location)
       :duration (= ?duration 10)
       :condition (and 
	    (at start (at ?v ?a))
            (at start (at ?p ?a))
            (at start (uncertified ?p))
       )
       :effect (and 
            (at start (not (uncertified ?p)))
            (at end (waiting ?p))
            (at end (certified ?p))
        )
    )

(:durative-action untrap
       :parameters (?v - fire_brigade ?p - acc_victim ?a - accident_location)
	:duration (= ?duration 25)
       :condition (and 
            (at start (at ?p ?a))
            (at start (at ?v ?a))
            (at start (certified ?p))
	    (at start (available ?v))
            (at start (waiting ?p))
	    (at start (trapped ?p))
       )
       :effect (and 
	    (at start (not (available ?v)))
            (at end (not (trapped ?p)))
	    (at end (untrapped ?p))
	    (at end (available ?v))
        )
    )

(:durative-action extinguish_fire
       :parameters (?v - fire_brigade ?p - car ?a - accident_location)
	:duration (= ?duration 20)
       :condition (and 
            (at start (at ?p ?a))
            (at start (at ?v ?a))
	    (at start (available ?v))
            (at start (certified ?p))
            (at start (waiting ?p))
	    (at start (on_fire ?p))
       )
       :effect (and 
	    (at start (not (available ?v)))
            (at end (not (on_fire ?p)))
            (at end (off_fire ?p))
	    (at end (available ?v))
        )
    )

  (:durative-action first_aid
       :parameters (?v - ambulance ?p - acc_victim ?a - accident_location )
	:duration (= ?duration 20)
       :condition (and 
            (at start (at ?p ?a))
            (at start (at ?v ?a))
            (at start (certified ?p))
            (at start (waiting ?p))
	    (at start (untrapped ?p))
       )
       :effect (and
	    (at start (not (waiting ?p)))
            (at end (waiting ?p))
            (at end (aided ?p))
        )
    )

  (:durative-action load_victim
       :parameters ( ?v - ambulance ?l - accident_location ?p - acc_victim)
	:duration (= ?duration 5)
       :condition (and 
            (at start (at ?v ?l))
            (at start (at ?p ?l))
            (at start (certified ?p))
            (at start (waiting ?p))
            (at start (aided ?p))
	    (at start (available ?v))
       )
       :effect (and 
            (at start (not (available ?v)))
            (at start (busy ?v))
            (at start (not (waiting ?p)))
	    (at start (not (at ?p ?l)))
            (at end (loaded ?p ?v))
        )
    )

  (:durative-action move
       :parameters ( ?v - vehicle ?o - location ?city - city ?l - location ?city1 - city ?r - route)
       :duration (= ?duration (/ (route-length ?r) (speed ?v)))
       :condition (and 
			(at start (at ?v ?o))
            		(at start (in_city ?o ?city))
            		(at start (in_city ?l ?city1))
            		(at start (connects ?r ?city ?city1))
       )
       :effect (and 
		  (at start (not (at ?v ?o)))
                  (at end (at ?v ?l))
        )
    )

;  (:durative-action move_in_city
;       :parameters ( ?V - vehicle ?O - location ?City - city ?L - location)
;       :duration(=?duration(/(distance ?O ?L) (speed ?V)))
;       :condition (and 
;            (at start (at ?V ?O))
;            (at start (in_city ?O ?City))
;            (at start (in_city ?L ?City))
;       )
;       :effect (and 
;            (at start (not (at ?V ?O)))
;            (at end (at ?V ?L))
;        )
;    )

  (:durative-action load_car
       :parameters ( ?v - tow_truck ?l - accident_location ?p - car)
       :duration (= ?duration 5)
       :condition (and 
            (at start (at ?v ?l))
            (at start (at ?p ?l))
            (at start (waiting ?p))
            (at start (certified ?p))
	    (at start (available ?v))
	    (at start (off_fire ?p))
       )
       :effect (and 
            (at start (not (available ?v)))
            (at start (busy ?v))
            (at start (not (waiting ?p)))
	    (at start (not (at ?p ?l)))
            (at end (loaded ?p ?v))
        )
    )

  (:durative-action unload_car
       :parameters ( ?p - car ?l - garage ?v - tow_truck )
       :duration (= ?duration 5)
       :condition (and 
       	    (at start (at ?v ?l))
            (at start (loaded ?p ?v))
	    (at start (busy ?v))
       )
       :effect (and 
            (at start (not (loaded ?p ?v)))
	    (at end (at ?p ?l))
            (at start (not (busy ?v)))
            (at end (waiting ?p))
            (at end (available ?v))
        )
    )

  (:durative-action unload_victim
       :parameters ( ?p - acc_victim ?l - hospital ?v - ambulance)
       :duration (= ?duration 5)
       :condition (and 
       	    (at start (at ?v ?l))
            (at start (loaded ?p ?v))
            (at start (certified ?p))
            (at start (aided ?p))
	    (at start (busy ?v))	    
       )
       :effect (and 
            (at start (not (loaded ?p ?v)))
	    (at end (at ?p ?l))
            (at end (not (busy ?v)))
            (at end (waiting ?p))
            (at end (available ?v))
        )
    )

  (:durative-action deliver_victim
       :parameters ( ?p - acc_victim ?l - hospital )
       :duration (= ?duration 10)
       :condition (and 
            (at start (at ?p ?l))
            (at start (waiting ?p))
            (at start (certified ?p))
            (at start (aided ?p))
       )
       :effect (and 
            (at start (not (waiting ?p)))
            (at start (not (certified ?p)))
            (at start (not (aided ?p)))
            (at end (delivered ?p))
        )
    )

  (:durative-action deliver_vehicle
       :parameters ( ?p - car ?l - garage )
       :duration (= ?duration 10)
       :condition (and 
            (at start (at ?p ?l))
            (at start (waiting ?p))
            (at start (certified ?p))
       )
       :effect (and 
            (at start (not (waiting ?p)))
            (at start (not (certified ?p)))
            (at end (delivered ?p))
        )
    )

)
