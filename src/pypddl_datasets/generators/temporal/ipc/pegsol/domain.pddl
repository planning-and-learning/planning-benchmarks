;; Peg Solitaire domain

(define (domain pegsolitaire-temporal)
    (:requirements :strips :durative-actions :typing)
    (:types location - object)
    (:predicates
        (in-line ?x ?y ?z - location)
        (occupied ?l - location)
        (free ?l - location)
    )

    (:durative-action jump
     :parameters (?from - location ?over - location ?to - location)
     :duration (= ?duration 1)
     :condition (and 
                    (over all (in-line ?from ?over ?to))
                    (at start (occupied ?from))
                    (at start (occupied ?over))
                    (at start (free ?to))
                )
     :effect (and
                 (at start (not (occupied ?from)))
                 (at start (not (occupied ?over)))
                 (at start (not (free ?to)))
                 (at end (free ?from))
                 (at end (free ?over))
                 (at end (occupied ?to))
             )
    )
)
