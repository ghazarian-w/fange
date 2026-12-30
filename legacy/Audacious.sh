#!/bin/bash

source ~/bin/SharedFunctions

###functions

seconds_playing="$(audtool current-song-output-length-seconds)" 
fpath="$(audtool current-song-filename)"
playlist_pos="$(audtool playlist-position)"
playlistn="$(audtool --current-playlist)"
#This is in milliseconds
notifDuration=9000
remMessage="REMOVED"
delMessage="DELETED"

removeFromList(){
    audtool playlist-delete "$playlist_pos"
    echo $[$(cat $musicCount) + 1] > $musicCount
    timer add-seconds $scoreMus
    audtool --playback-play
    current
}

keep(){
    removeFromList
    notify-send -t $notifDuration "$remMessage : $fpath"
    echo "$remMessage : $fpath" >> $logAudacious
}
deleting(){
    removeFromList
    gio trash "$fpath"
    notify-send -t $notifDuration "$delMessage : $fpath" 
    echo "$delMessage : $fpath" >> $logAudacious
}
lvlSet() {

    local message result

    # Embed the rating and update the cumulative playlists.
    if ! result=$(
        "$HOME/bin/fange-rate" "$fpath" "$lvl" "$RFo"
    ); then

        printf '%s\n' "$result" >&2

        notify-send -u critical -t "$notifDuration" \
            "FANGE: Evaluation incomplete" \
            "$result" || :

        return 1
    fi

    message="Sorted as lvl $lvl : $fpath"

    # Preserve existing history and restoration functionality.
    if ! printf '%s\n' "$fpath" > "$RFo/Last.log" ||
       ! printf '%s\n' "$message" >> "$logAudacious"; then

        notify-send -u critical -t "$notifDuration" \
            "Rating saved, but logging failed" \
            "$fpath" || :

        return 1
    fi

    # Metadata writing takes longer than the old grep operation.
    # Avoid removing another track if playback advanced meanwhile.

    if [[ $(audtool --current-playlist) != "$playlistn" ||
          $(audtool playlist-position) != "$playlist_pos" ||
          $(audtool current-song-filename) != "$fpath" ]]; then

        notify-send -t "$notifDuration" \
            "Level $lvl saved — playback changed" \
            "Evaluation playlist left untouched: $fpath" || :

        return 0
    fi

    notify-send -t "$notifDuration" "$message" || :

    removeFromList
}
current(){
    audtool --current-song > $SFo/Currentlyplaying.txt
}
favorite(){
    audtool --set-current-playlist 1 
    audtool --playlist-addurl "$fpath"
    audtool  --set-current-playlist "$playlistn"
    removeFromList
    notify-send -t $notifDuration "FAVORITED: $fpath" 
    echo FAVORITED: $fpath >> $logAudacious
}
favoriteConservative(){
    audtool --set-current-playlist 1 
    audtool --playlist-addurl "$fpath"
    audtool  --set-current-playlist "$playlistn"
    notify-send -t $notifDuration "FAVORITED: $fpath" 
    echo FAVORITED: $fpath >> $logAudacious
    audtool --playback-play --playback-seek "$seconds_playing"
    echo $[$(cat $musicCount) + 1] > $musicCount
    timer add-seconds $scoreMus
}

# Avoid accidentally deleting next song if pressed delete too late and it
# already advanced to the next song.
if [ $seconds_playing -gt 5 ]; then
    case "$1" in
        -0)
            lvl=0
            lvlSet
           ;;
        -1)
            lvl=1
            lvlSet
            ;;
        -2)
            lvl=2
            lvlSet
            ;;
        -3)
            lvl=3
            lvlSet
            ;;
        -4)
            lvl=4
            lvlSet
            ;;
        -F) favorite ;;
        -D) deleting ;;
        -C) current ;;
    esac
fi

if [[ -z "$1" ]]; then
    # Reverse the playlist and pause playback
    savedSongName="$(audtool current-song)"
    audtool --playlist-reverse
    #audtool --playback-pause

    fpath="$(audtool current-song-filename)"
    playlist_pos="$(audtool playlist-position)"
    playlistn="$(audtool --current-playlist)"

    # Prompt user with Zenity dialog
    # Kills any existing windows so there is only one and it's the lastest.
        #Since it's launched from audacious, the normal command won't work. So we are sending a SIGKILL
        pkill -9 -f 'zenity.*Niveau'
        sleep 0.1
    
        selection=$(zenity --list "0" "1" "2" "3" "4" "DELETE" "RESTORE LAST" "RÉÉCOUTER" --column="" --text="$(audtool --current-song && echo "" && fortune -s)" --title="Niveau de cette piste" $zenityTall) 

        case "$selection" in
        "0")
            lvl=0
            lvlSet
            ;;
        "1")
            lvl=1
            lvlSet
            ;;
        "2")
            lvl=2
            lvlSet
            ;;
        "3")
            lvl=3
            lvlSet
            ;;
        "4")
            lvl=4
            lvlSet
            ;;
        "DELETE")
            deleting
            ;;
        "RESTORE LAST")
            audtool select-playing playlist-addurl "$(cat $RFo/Last.log)"
            audtool --playback-seek 0 --playback-play
            ;;
        "RÉÉCOUTER")
            # Resume playback from the beginning of the song
            audtool --playback-seek 0 --playback-play
            ;;
        esac
fi
